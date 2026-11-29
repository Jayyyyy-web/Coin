"""Round 3, candidate B: noise-area intraday momentum (Zarattini, Aziz & Barbon 2024) on index / gold CFDs.

Rules (as in the paper / the independent OOS replication by Paz Serpa 2026):
  session 09:30-16:00 New York; open = 09:30 bar open; prev close = previous session's 15:59 close
  sigma(HH:MM) = mean over the previous L sessions of |close(HH:MM)/open - 1|
  UB = max(open, prev close) * (1 + sigma), LB = min(open, prev close) * (1 - sigma)
  every F minutes from 10:00: long if close > UB and > VWAP, short if close < LB and < VWAP, else flat
  (VWAP: HistData has no volume, so a running TWAP of 1m closes is used as the proxy)
  orders fill at the NEXT 1m bar open (conservative); everything closed at the 15:59 close.
Sizing: (a) 1x notional, (b) the paper's vol target: leverage = min(4, 2% / 14-day daily vol).
Costs: one full spread per round trip (NAS100 1.5 pts, US500 0.5 pts, XAUUSD $0.30), charged on every change.
Data: HistData M1 bid 2015-01 -> 2026-11 (NSXUSD, SPXUSD, XAUUSD).
"""
import os
from itertools import product

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from data import load_histdata_utc

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")
PNG_DIR = os.environ.get("SRB_PNG_DIR", OUT)
SYMS = {"NAS100": ("NSXUSD", 1.5), "US500": ("SPXUSD", 0.5), "XAUUSD": ("XAUUSD", 0.30)}
N_MIN = 390


def day_matrix(hd_sym):
    df = load_histdata_utc(hd_sym)
    ny = pd.to_datetime(df.t, unit="s").dt.tz_localize("UTC").dt.tz_convert("America/New_York").dt.tz_localize(None)
    sec = ny.values.astype("datetime64[s]").astype(np.int64)
    day = sec // 86400; mod = (sec % 86400) // 60 - 570
    keep = (mod >= 0) & (mod < N_MIN)
    d, m = day[keep], mod[keep]
    days, di = np.unique(d, return_inverse=True)
    O = np.full((len(days), N_MIN), np.nan); C = np.full((len(days), N_MIN), np.nan)
    O[di, m] = df.o.values[keep]; C[di, m] = df.c.values[keep]
    good = (~np.isnan(C)).sum(1) >= 300            # drop half days / gaps
    days, O, C = days[good], O[good], C[good]
    C = pd.DataFrame(C).T.ffill().bfill().T.values   # fill missing minutes inside a day
    Ofill = np.where(np.isnan(O), np.roll(C, 1, axis=1), O); Ofill[:, 0] = np.where(np.isnan(O[:, 0]), C[:, 0], O[:, 0])
    return pd.to_datetime(days * 86400, unit="s"), Ofill, C


def backtest(dates, O, C, spread, L=14, F=30, vwap=True, long_only=False, spread_mult=1.0):
    n = len(dates)
    op = O[:, 0]
    move = np.abs(C / op[:, None] - 1)
    sig = pd.DataFrame(move).rolling(L, min_periods=L).mean().shift(1).values
    prev_close = np.r_[np.nan, C[:-1, -1]]
    up = np.maximum(op, prev_close)[:, None] * (1 + sig)
    lo = np.minimum(op, prev_close)[:, None] * (1 - sig)
    tw = np.cumsum(C, 1) / np.arange(1, N_MIN + 1)
    dret = np.r_[np.nan, C[1:, -1] / C[:-1, -1] - 1]
    vol = pd.Series(dret).rolling(14, min_periods=10).std().shift(0).values   # known at today's open: uses up to yesterday
    vol = np.r_[np.nan, vol[:-1]]
    lev = np.minimum(4.0, 0.02 / vol)
    marks = list(range(F if F >= 30 else 30, N_MIN, F))       # first decision at 10:00
    marks = [j for j in marks if j < N_MIN - 1]
    r1 = np.zeros(n); ntr = np.zeros(n, int); gross = np.zeros(n)
    trade_ret = []
    for d in range(n):
        if np.isnan(sig[d, 0]) or np.isnan(prev_close[d]):
            r1[d] = np.nan; continue
        pos = 0; entry_px = None; acc = 0.0; g = 0.0; tr_acc = 0.0
        for idx, j in enumerate(marks):
            px = C[d, j - 1]
            s = 0
            if px > up[d, j - 1] and (not vwap or px > tw[d, j - 1]):
                s = 1
            elif px < lo[d, j - 1] and (not vwap or px < tw[d, j - 1]) and not long_only:
                s = -1
            exec_px = O[d, j]
            nxt = marks[idx + 1] if idx + 1 < len(marks) else None
            end_px = O[d, nxt] if nxt is not None else C[d, -1]
            if s != pos:
                cost = abs(s - pos) * spread * spread_mult / 2 / exec_px
                acc -= cost
                if pos != 0 and s != pos:
                    trade_ret.append(tr_acc - spread * spread_mult / exec_px); tr_acc = 0.0
                if s != 0 and s != pos:
                    ntr[d] += 1
                pos = s
            seg = pos * (end_px / exec_px - 1)
            acc += seg; g += seg; tr_acc += seg
        if pos != 0:
            trade_ret.append(tr_acc - spread * spread_mult / C[d, -1])
        r1[d] = acc; gross[d] = g
    res = pd.DataFrame({"date": dates, "r1": r1, "gross": gross, "lev": lev, "trades": ntr}).dropna(subset=["r1"])
    res["rvt"] = res.r1 * res.lev.fillna(1.0)
    return res, np.array(trade_ret)


def perf(r):
    r = np.asarray(r, float)
    if len(r) < 20:
        return dict(ann=np.nan, vol=np.nan, sharpe=np.nan, mdd=np.nan)
    eq = np.cumprod(1 + r)
    yrs = len(r) / 252
    ann = eq[-1] ** (1 / yrs) - 1
    vol = r.std() * np.sqrt(252)
    mdd = (1 - eq / np.maximum.accumulate(eq)).max()
    return dict(ann=ann * 100, vol=vol * 100, sharpe=r.mean() / r.std() * np.sqrt(252) if r.std() > 0 else np.nan,
                mdd=mdd * 100)


def prop_sim(r, target=0.10, max_loss=0.10, daily_loss=0.05, max_days=None):
    """Rolling-start prop challenge on daily returns (end-of-day check only, so optimistic on daily limits)."""
    r = np.asarray(r); out = []
    for s in range(0, len(r) - 30):
        eq = 1.0; res = None
        for k in range(s, len(r)):
            if r[k] <= -daily_loss: res = ("fail", k - s + 1); break
            eq *= 1 + r[k]
            if eq >= 1 + target: res = ("pass", k - s + 1); break
            if eq <= 1 - max_loss: res = ("fail", k - s + 1); break
            if max_days and k - s + 1 >= max_days: res = ("timeout", k - s + 1); break
        if res: out.append(res)
    o = pd.DataFrame(out, columns=["res", "days"])
    return (o.res == "pass").mean() * 100, o[o.res == "pass"].days.median(), len(o)


def main():
    rows, yearly, curves, nvar = [], [], {}, 0
    periods = {"2015-2026": None, "2015-2020": (2015, 2020), "2021-2026": (2021, 2026), "2025-2026": (2025, 2026)}
    for sym, (hd, spread) in SYMS.items():
        dates, O, C = day_matrix(hd)
        grid = [dict(L=L, F=F, vwap=v, long_only=False) for L, F, v in product((10, 14, 20), (15, 30, 60), (True, False))]
        grid += [dict(L=14, F=30, vwap=True, long_only=True), dict(L=14, F=30, vwap=True, long_only=False, spread_mult=2.0),
                 dict(L=14, F=30, vwap=True, long_only=False, spread_mult=0.0)]
        for g in grid:
            nvar += 1
            res, trs = backtest(dates, O, C, spread, **g)
            base = g == dict(L=14, F=30, vwap=True, long_only=False)
            row = dict(symbol=sym, **{k: g.get(k) for k in ("L", "F", "vwap", "long_only")},
                       spread_mult=g.get("spread_mult", 1.0), trades=len(trs),
                       net_bp_per_trade=trs.mean() * 1e4 if len(trs) else np.nan,
                       win=(trs > 0).mean() * 100 if len(trs) else np.nan)
            for pn, pr in periods.items():
                sub = res if pr is None else res[(res.date.dt.year >= pr[0]) & (res.date.dt.year <= pr[1])]
                p1, pv = perf(sub.r1), perf(sub.rvt)
                row.update({f"{pn}_ann1x": p1["ann"], f"{pn}_sh": p1["sharpe"], f"{pn}_annVT": pv["ann"],
                            f"{pn}_mddVT": pv["mdd"]})
            rows.append(row)
            if base:
                curves[sym] = res
                for y, s in res.groupby(res.date.dt.year):
                    pv = perf(s.rvt); p1 = perf(s.r1)
                    yearly.append(dict(symbol=sym, year=y, ann1x=p1["ann"], annVT=pv["ann"], sharpe=p1["sharpe"], mddVT=pv["mdd"]))
            print(sym, g, round(row["2015-2026_sh"], 2), round(row["2021-2026_sh"], 2), flush=True)
    R = pd.DataFrame(rows); Y = pd.DataFrame(yearly)
    R.to_csv(os.path.join(OUT, "r3_noise_area.csv"), index=False); Y.to_csv(os.path.join(OUT, "r3_noise_area_yearly.csv"), index=False)
    # prop-challenge simulation on the base NAS100 strategy at several risk scalings
    prop = []
    for sym in curves:
        for scale in (0.5, 1.0, 2.0):
            r = curves[sym].rvt.values * scale
            for md in (None, 30):
                pr, dd, n = prop_sim(r, max_days=md)
                prop.append(dict(symbol=sym, scale=scale, max_days=md or "none", pass_pct=pr, median_days_to_pass=dd, starts=n))
    P = pd.DataFrame(prop); P.to_csv(os.path.join(OUT, "r3_noise_area_prop.csv"), index=False)
    for ext, d in (("png", PNG_DIR), ("svg", OUT)):
        fig, ax = plt.subplots(figsize=(11, 5))
        for sym, res in curves.items():
            ax.plot(res.date, np.cumprod(1 + res.rvt.values), label=f"{sym} vol-targeted")
            ax.plot(res.date, np.cumprod(1 + res.r1.values), ls=":", label=f"{sym} 1x")
        ax.set_yscale("log"); ax.grid(alpha=0.3); ax.legend(fontsize=8); ax.axvline(pd.Timestamp("2024-05-01"), color="k", lw=0.8, ls="--")
        ax.set_title("Noise-area intraday momentum (L=14, 30-min, VWAP proxy), net of spread. Dashed line = end of paper sample")
        fig.tight_layout(); fig.savefig(os.path.join(d, f"r3_noise_area_equity.{ext}"), dpi=110); plt.close(fig)
    print("variants", nvar)


if __name__ == "__main__":
    main()
