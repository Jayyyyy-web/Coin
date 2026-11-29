"""Python port of SweepRB_EA.mq5 (Jayyyyy-web/Coin) + event-driven bar backtester.

Signals are evaluated exactly like the EA: once per new 5m bar, on the last
CLOSED 5m bar, with 15m confluence computed from closed 15m bars.  Order and
position management (pending expiry, TP-kill, break-even, SL/TP) runs on 1-minute
bars, standing in for MT5 ticks.  Inside one 1m bar the order of highs and lows is
unknown, so every ambiguity is resolved AGAINST the strategy (see README).

Prices are bid (as in the data).  ask = bid + spread.  Buy orders fill / TP at ask
levels on entry and bid on exit; sells the reverse, exactly as in MT5.
"""
from dataclasses import dataclass, field, replace
import math

import numpy as np
import pandas as pd

from data import load, resample

ASIA, NY = 0, 1


@dataclass
class SymSpec:
    point: float          # MT5 _Point
    tick: float           # SYMBOL_TRADE_TICK_SIZE
    contract: float       # money per 1.0 price move per 1.0 lot
    spread: float         # modelled constant spread (price units), includes commission
    vol_step: float = 0.01
    vol_min: float = 0.01


SPECS = {
    # spread chosen to resemble a typical retail ECN cost (raw spread + commission)
    "EURUSD": SymSpec(point=0.00001, tick=0.00001, contract=100_000, spread=0.00012),  # 1.2 pips all-in
    "GBPUSD": SymSpec(point=0.00001, tick=0.00001, contract=100_000, spread=0.00015),
    "XAUUSD": SymSpec(point=0.01, tick=0.01, contract=100, spread=0.30),               # 30 cents
    "NAS100": SymSpec(point=0.01, tick=0.01, contract=1, spread=1.5),                  # 1.5 index pts
    "US500":  SymSpec(point=0.01, tick=0.01, contract=1, spread=0.5),
    "BTCUSD": SymSpec(point=0.01, tick=0.01, contract=1, spread=20.0),                 # $20 CFD spread
    "ETHUSD": SymSpec(point=0.01, tick=0.01, contract=1, spread=2.0),
}


@dataclass
class Params:                      # == EA input defaults
    preset: int = ASIA
    max_trades: int = 2
    min_wick_pct: float = 40
    entry_wick_pct: float = 0
    pending_bars: int = 6
    sl_buffer_pts: float = 20
    max_sl_pts: float = 0
    htf_lookback: int = 96
    use_fvg: bool = True
    use_ifvg: bool = True
    use_ob: bool = True
    ob_displace_atr: float = 1.0
    smt_symbol: str = ""
    risk_pct: float = 1.0
    tp_mode: int = 0                # 0 = fixed R, 1 = opposite side of range
    rr: float = 2.0
    break_even: bool = True
    be_r: float = 1.0
    flatten_at_end: bool = False
    start_balance: float = 10_000.0
    spread_mult: float = 1.0
    pessimistic: bool = True       # resolve same-1m-bar ambiguities against the strategy


def preset_minutes(p):
    if p.preset == ASIA:
        return 570, 1200, 1200, 180
    return 120, 300, 585, 720


def dur_min(a, b):
    d = (b - a + 1440) % 1440
    return 1440 if d == 0 else d


def get_session(ny, gRS, gRE, gES, gEE):
    """Exact port of GetSession() with InpServerToNY folded away (we already work in NY time)."""
    es = ny - ny % 86400 + gES * 60
    if es > ny:
        es -= 86400
    ee = es + dur_min(gES, gEE) * 60
    re = es - es % 86400 + gRE * 60
    if re > es:
        re -= 86400
    rs = re - dur_min(gRS, gRE) * 60
    return (rs, re, es, ee), ny < ee


class Bars:
    def __init__(self, df):
        self.t = df["t"].values.astype(np.int64)
        self.o = df["o"].values.astype(float)
        self.h = df["h"].values.astype(float)
        self.l = df["l"].values.astype(float)
        self.c = df["c"].values.astype(float)

    def range_hl(self, frm, to, min_bars):
        """CopyRates(sym, TF, from, to-1): bars whose open time is in [frm, to-1]."""
        a = np.searchsorted(self.t, frm, "left")
        b = np.searchsorted(self.t, to - 1, "right")
        n = b - a
        if n < min_bars or n <= 0:
            return None
        return self.h[a:b].max(), self.l[a:b].min()


def overlap(aLo, aHi, bLo, bHi):
    return aHi >= bLo and aLo <= bHi


def htf_zone(m15: Bars, now, is_buy, zLo, zHi, p: Params):
    cur = now - now % 900
    end = np.searchsorted(m15.t, cur, "left")          # bars with open < current 15m bar = closed
    cnt = p.htf_lookback + 3
    st = max(0, end - cnt)
    n = end - st
    if n < 20:
        return False
    # reverse so index 0 = newest closed bar (ArraySetAsSeries)
    H = m15.h[st:end][::-1]; L = m15.l[st:end][::-1]
    O = m15.o[st:end][::-1]; C = m15.c[st:end][::-1]
    atr = 0.0
    for k in range(14):
        atr += max(H[k], C[k + 1]) - min(L[k], C[k + 1])
    atr /= 14.0

    for i in range(0, n - 2):
        if p.use_fvg:
            if not is_buy and H[i] < L[i + 2]:
                lo, hi = H[i], L[i + 2]
                if not (C[:i] > hi).any() and overlap(zLo, zHi, lo, hi):
                    return True
            if is_buy and L[i] > H[i + 2]:
                lo, hi = H[i + 2], L[i]
                if not (C[:i] < lo).any() and overlap(zLo, zHi, lo, hi):
                    return True
        if p.use_ifvg:
            if not is_buy and L[i] > H[i + 2]:            # bullish FVG -> bearish iFVG
                lo, hi = H[i + 2], L[i]
                inv = -1
                for k in range(i - 1, -1, -1):
                    if C[k] < lo:
                        inv = k; break
                if inv >= 0 and not (C[:inv] > hi).any() and overlap(zLo, zHi, lo, hi):
                    return True
            if is_buy and H[i] < L[i + 2]:                # bearish FVG -> bullish iFVG
                lo, hi = H[i], L[i + 2]
                inv = -1
                for k in range(i - 1, -1, -1):
                    if C[k] > hi:
                        inv = k; break
                if inv >= 0 and not (C[:inv] < lo).any() and overlap(zLo, zHi, lo, hi):
                    return True
    if p.use_ob:
        for j in range(1, n):
            body = abs(C[j - 1] - O[j - 1])
            if body < p.ob_displace_atr * atr:
                continue
            if not is_buy and C[j] > O[j] and C[j - 1] < O[j - 1] and C[j - 1] < L[j]:
                lo, hi = L[j], H[j]
                if not (C[:max(j - 1, 0)] > hi).any() and overlap(zLo, zHi, lo, hi):
                    return True
            if is_buy and C[j] < O[j] and C[j - 1] > O[j - 1] and C[j - 1] > H[j]:
                lo, hi = L[j], H[j]
                if not (C[:max(j - 1, 0)] < lo).any() and overlap(zLo, zHi, lo, hi):
                    return True
    return False


def smt(other: Bars, is_buy, rb_time, sess):
    rs, re, es, ee = sess
    a = other.range_hl(rs, re, 3)
    if a is None:
        return False
    b = other.range_hl(re, rb_time + 300, 1)
    if b is None:
        return False
    oh, ol = a; wh, wl = b
    return (wl >= ol) if is_buy else (wh <= oh)


@dataclass
class Trade:
    side: int; signal_time: int; fill_time: int; fill: float; sl0: float; tp: float
    lots: float; risk_money: float; exit_time: int = 0; exit: float = 0.0; pnl: float = 0.0
    reason: str = ""; r: float = 0.0; be: bool = False; balance_after: float = 0.0


def run(sym: str, p: Params, start=None, end=None, verbose=False):
    spec = SPECS[sym]
    sp = spec.spread * p.spread_mult
    m1df = load(sym)
    if start is not None:
        m1df = m1df[m1df.t >= start]
    if end is not None:
        m1df = m1df[m1df.t < end]
    m1 = Bars(m1df)
    m5 = Bars(resample(m1df, 300))
    m15 = Bars(resample(m1df, 900))
    other = Bars(resample(load(p.smt_symbol), 300)) if p.smt_symbol else None
    gRS, gRE, gES, gEE = preset_minutes(p)

    def NP(x):
        return round(round(x / spec.tick) * spec.tick, 10)

    balance = p.start_balance
    trades = []
    pending = None          # dict
    pos = None              # Trade
    last_bucket = -1
    last_rb = -1
    session_fills = {}      # eStart -> count of DEAL_ENTRY_IN
    stats = dict(signals=0, placed=0, market=0, expired=0, tp_killed=0, window_killed=0,
                 sized_out=0, no_conf=0, sweeps=0)

    def close(t, px, reason):
        nonlocal pos, balance
        pnl = (px - pos.fill) * pos.lots * spec.contract * (1 if pos.side > 0 else -1)
        balance += pnl
        pos.exit_time, pos.exit, pos.pnl, pos.reason = t, px, pnl, reason
        pos.r = pnl / pos.risk_money if pos.risk_money else 0
        pos.balance_after = balance
        trades.append(pos)
        pos = None

    def lots_for(fill, sl):
        risk_money = balance * p.risk_pct / 100.0
        loss_per_lot = abs(fill - sl) * spec.contract
        if loss_per_lot <= 0:
            return 0.0
        lots = math.floor((risk_money / loss_per_lot) / spec.vol_step + 1e-9) * spec.vol_step
        return 0.0 if lots < spec.vol_min else round(lots, 2)

    T, O, H, L, C = m1.t, m1.o, m1.h, m1.l, m1.c
    for i in range(len(T)):
        t = T[i]; o = O[i]; h = H[i]; l = L[i]
        sess, in_win = get_session(t, gRS, gRE, gES, gEE)
        rs, re, es, ee = sess

        # ---- tick at bar open: ManagePending / ManageOpen / FlattenAtEnd
        if pending is not None:
            kill = (not in_win) or (t - pending["setup"] >= p.pending_bars * 300)
            if pending["buy"] and o + sp >= pending["tp"]:
                kill = True; stats["tp_killed"] += 1
            if (not pending["buy"]) and o <= pending["tp"]:
                kill = True; stats["tp_killed"] += 1
            if kill:
                if not in_win: stats["window_killed"] += 1
                elif t - pending["setup"] >= p.pending_bars * 300: stats["expired"] += 1
                pending = None
        if pos is not None:
            # gap through SL / TP at the open
            if pos.side > 0:
                if o <= pos.sl: close(t, o, "SL" if pos.sl < pos.fill else "BE")
                elif o >= pos.tp: close(t, pos.tp, "TP")
            else:
                if o + sp >= pos.sl: close(t, o + sp, "SL" if pos.sl > pos.fill else "BE")
                elif o + sp <= pos.tp: close(t, pos.tp, "TP")
        if pos is not None and not in_win and p.flatten_at_end:
            close(t, o if pos.side > 0 else o + sp, "FLAT")

        # ---- new entry-TF bar
        bucket = t - t % 300
        if bucket != last_bucket:
            last_bucket = bucket
            if in_win and pending is None and pos is None and session_fills.get(es, 0) < p.max_trades:
                k = np.searchsorted(m5.t, bucket, "left") - 1        # last closed 5m bar
                if k >= 0 and m5.t[k] >= es and m5.t[k] != last_rb:
                    rhl = m5.range_hl(rs, re, 3)
                    if rhl is not None:
                        rh, rl = rhl
                        bo, bh, bl, bc, bt = m5.o[k], m5.h[k], m5.l[k], m5.c[k], m5.t[k]
                        rng = bh - bl
                        order = None
                        if rng > 0:
                            body_top = max(bo, bc); body_bot = min(bo, bc)
                            if bh > rh and bc < rh:
                                stats["sweeps"] += 1
                                wick = bh - body_top
                                if wick / rng * 100 >= p.min_wick_pct:
                                    if confluence(False, body_top, bh, bt, sess, m15, other, t, p):
                                        last_rb = bt
                                        entry = body_top + wick * p.entry_wick_pct / 100
                                        sl = bh + p.sl_buffer_pts * spec.point + sp
                                        order = (False, entry, sl)
                                    else:
                                        stats["no_conf"] += 1
                            elif bl < rl and bc > rl:
                                stats["sweeps"] += 1
                                wick = body_bot - bl
                                if wick / rng * 100 >= p.min_wick_pct:
                                    if confluence(True, bl, body_bot, bt, sess, m15, other, t, p):
                                        last_rb = bt
                                        entry = body_bot - wick * p.entry_wick_pct / 100
                                        sl = bl - p.sl_buffer_pts * spec.point
                                        order = (True, entry, sl)
                                    else:
                                        stats["no_conf"] += 1
                        if order is not None:
                            stats["signals"] += 1
                            is_buy, entry, sl = order
                            entry = NP(entry); sl = NP(sl)
                            bid, ask = o, o + sp
                            market = (entry >= ask) if is_buy else (entry <= bid)
                            fill = (ask if is_buy else bid) if market else entry
                            ok = not (fill <= sl if is_buy else fill >= sl)
                            if ok:
                                risk = abs(fill - sl)
                                if p.max_sl_pts > 0 and risk / spec.point > p.max_sl_pts:
                                    ok = False
                            if ok:
                                tp = (fill + risk * p.rr if is_buy else fill - risk * p.rr) if p.tp_mode == 0 \
                                    else (rh if is_buy else rl)
                                tp = NP(tp)
                                ok = not (tp <= fill if is_buy else tp >= fill)
                            if ok:
                                lots = lots_for(fill, sl)
                                if lots <= 0:
                                    stats["sized_out"] += 1; ok = False
                            if ok:
                                stats["placed"] += 1
                                risk_money = lots * abs(fill - sl) * spec.contract
                                if market:
                                    stats["market"] += 1
                                    pos = Trade(1 if is_buy else -1, bt, t, fill, sl, tp, lots, risk_money)
                                    pos.sl = sl
                                    session_fills[es] = session_fills.get(es, 0) + 1
                                else:
                                    pending = dict(buy=is_buy, entry=entry, sl=sl, tp=tp, lots=lots,
                                                   setup=t, sig=bt, es=es)

        # ---- intrabar path of this 1m bar (pessimistic ordering)
        fresh = False
        if pending is not None:
            pb = pending
            filled = (l + sp <= pb["entry"]) if pb["buy"] else (h >= pb["entry"])
            tp_touch = (h + sp >= pb["tp"]) if pb["buy"] else (l <= pb["tp"])
            if filled:
                pos = Trade(1 if pb["buy"] else -1, pb["sig"], t, pb["entry"], pb["sl"], pb["tp"], pb["lots"],
                            pb["lots"] * abs(pb["entry"] - pb["sl"]) * spec.contract)
                pos.sl = pb["sl"]
                session_fills[pb["es"]] = session_fills.get(pb["es"], 0) + 1
                pending = None
                fresh = True
                sl_touch = (l <= pos.sl) if pos.side > 0 else (h + sp >= pos.sl)
                tp_hit = (h >= pos.tp) if pos.side > 0 else (l + sp <= pos.tp)
                if not p.pessimistic:
                    if tp_hit:
                        close(t, pos.tp, "TP")
                    elif sl_touch:
                        close(t, pos.sl, "SL")
                elif sl_touch:
                    close(t, pos.sl, "SL")
                elif tp_touch:
                    # could have run to TP before filling (EA would delete the order): assume no trade
                    pos = None
                    session_fills[pb["es"]] -= 1
                    stats["tp_killed"] += 1
            elif tp_touch:
                pending = None; stats["tp_killed"] += 1
        if pos is not None:
            if pos.side > 0:
                if not fresh and l <= pos.sl:
                    close(t, pos.sl, "SL" if pos.sl < pos.fill else "BE")
                elif not fresh and h >= pos.tp:
                    close(t, pos.tp, "TP")
                elif p.break_even and not pos.be and h - pos.fill >= (pos.fill - pos.sl) * p.be_r:
                    pos.be = True; pos.sl = NP(pos.fill)
                    if p.pessimistic and l <= pos.sl:   # may have come back to entry inside the minute
                        close(t, pos.sl, "BE")
            else:
                if not fresh and h + sp >= pos.sl:
                    close(t, pos.sl, "SL" if pos.sl > pos.fill else "BE")
                elif not fresh and l + sp <= pos.tp:
                    close(t, pos.tp, "TP")
                elif p.break_even and not pos.be and pos.fill - (l + sp) >= (pos.sl - pos.fill) * p.be_r:
                    pos.be = True; pos.sl = NP(pos.fill)
                    if p.pessimistic and h + sp >= pos.sl:
                        close(t, pos.sl, "BE")

    if pos is not None:                      # mark-to-market at the end of data
        close(T[-1], C[-1] if pos.side > 0 else C[-1] + sp, "EOD")
    return trades, stats


def confluence(is_buy, zLo, zHi, rb_time, sess, m15, other, now, p):
    use_smt = bool(p.smt_symbol)
    use_zone = p.use_fvg or p.use_ifvg or p.use_ob
    if not use_smt and not use_zone:
        return True
    if use_smt and smt(other, is_buy, rb_time, sess):
        return True
    if use_zone and htf_zone(m15, now, is_buy, zLo, zHi, p):
        return True
    return False


# ------------------------------------------------------------------ metrics
def to_df(trades):
    if not trades:
        return pd.DataFrame()
    df = pd.DataFrame([t.__dict__ for t in trades])
    for c in ("signal_time", "fill_time", "exit_time"):
        df[c] = pd.to_datetime(df[c], unit="s")
    return df


def metrics(trades, start_balance=10_000.0):
    df = to_df(trades)
    if df.empty:
        return dict(trades=0, win_rate=np.nan, avg_r=np.nan, pf=np.nan, max_dd_pct=0.0,
                    net_pct=0.0, end_balance=start_balance, be_exits=0)
    eq = np.concatenate([[start_balance], df["balance_after"].values])
    peak = np.maximum.accumulate(eq)
    dd = ((peak - eq) / peak).max() * 100
    gp = df.pnl[df.pnl > 0].sum(); gl = -df.pnl[df.pnl < 0].sum()
    return dict(trades=len(df), win_rate=(df.pnl > 0).mean() * 100, avg_r=df.r.mean(),
                pf=(gp / gl) if gl > 0 else np.inf, max_dd_pct=dd,
                net_pct=(eq[-1] / start_balance - 1) * 100, end_balance=eq[-1],
                be_exits=int((df.reason == "BE").sum()))
