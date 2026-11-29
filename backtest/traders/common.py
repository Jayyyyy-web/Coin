"""Shared engine for the trader-strategy study (round 4).

Data:  1-minute bid bars in New York wall-clock time (int64 seconds, DST aware).
       HistData 2015-2026 for FX / gold / indices; Binance BTCUSDT spot 2017-08 -> 2026-11.
Costs: one constant all-in spread per symbol (raw spread + commission), BTC proportional (2 bp).
Fills: conservative 1-minute rules. Buy at ask (= bid + spread), sell at bid. Inside one 1m bar the
       order of highs and lows is unknown, so a bar touching both stop and target counts as a STOP,
       and a pending order's fill bar can only stop out, never hit the target.
"""
import glob
import os

import numpy as np
import pandas as pd
from numba import njit

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DATA = os.path.join(ROOT, "data")
CACHE = os.path.join(ROOT, "npcache")
os.makedirs(CACHE, exist_ok=True)

HD = {"EURUSD": "EURUSD", "GBPUSD": "GBPUSD", "USDJPY": "USDJPY", "XAUUSD": "XAUUSD",
      "NAS100": "NSXUSD", "US500": "SPXUSD"}
SPREAD = {"EURUSD": 0.00012, "GBPUSD": 0.00015, "USDJPY": 0.012, "XAUUSD": 0.30,
          "NAS100": 1.5, "US500": 0.5}
BTC_SPREAD_FRAC = 0.0002
SYMBOLS = ["EURUSD", "GBPUSD", "USDJPY", "XAUUSD", "NAS100", "US500", "BTCUSD"]


def _ny_wall(utc_sec):
    idx = pd.to_datetime(utc_sec, unit="s").tz_localize("UTC").tz_convert("America/New_York").tz_localize(None)
    return idx.values.astype("datetime64[s]").astype(np.int64)


def load_m1(sym):
    f = os.path.join(CACHE, f"{sym}.npz")
    if os.path.exists(f):
        z = np.load(f)
        return {k: z[k] for k in z.files}
    if sym == "BTCUSD":
        files = sorted(glob.glob(os.path.join(DATA, "binance", "older", "BTCUSDT-1m-*.csv")) +
                       glob.glob(os.path.join(DATA, "binance", "long", "BTCUSDT-1m-*.csv")) +
                       glob.glob(os.path.join(DATA, "binance", "BTCUSDT-1m-*.csv")))
        dfs = []
        for fn in files:
            d = pd.read_csv(fn, header=None, usecols=[0, 1, 2, 3, 4], names=["t", "o", "h", "l", "c"])
            d = d[pd.to_numeric(d["t"], errors="coerce").notna()].astype(float)
            ts = d["t"].astype(np.int64).values
            d["t"] = ts // np.where(ts > 1e14, 1_000_000, 1_000)
            dfs.append(d)
        df = pd.concat(dfs, ignore_index=True)
        t = _ny_wall(df["t"].values)
    else:
        code = HD[sym]
        files = sorted(glob.glob(os.path.join(DATA, "histdata", "csv", f"DAT_ASCII_{code}_M1_*.csv")) +
                       glob.glob(os.path.join(DATA, "histdata", "csv_long", f"DAT_ASCII_{code}_M1_*.csv")))
        df = pd.concat([pd.read_csv(fn, sep=";", header=None, names=["t", "o", "h", "l", "c", "v"]) for fn in files],
                       ignore_index=True)
        ts = pd.to_datetime(df["t"], format="%Y%m%d %H%M%S") + pd.Timedelta(hours=5)   # EST (no DST) -> UTC
        t = _ny_wall(ts.values.astype("datetime64[s]").astype(np.int64))
    out = pd.DataFrame({"t": t, "o": df.o.values, "h": df.h.values, "l": df.l.values, "c": df.c.values})
    out = out.drop_duplicates("t").sort_values("t").reset_index(drop=True)
    d = {k: out[k].values for k in ["t", "o", "h", "l", "c"]}
    np.savez(f, **d)
    return d


def spread_arr(sym, c):
    if sym == "BTCUSD":
        return c * BTC_SPREAD_FRAC
    return np.full(len(c), SPREAD[sym])


# ---------------------------------------------------------------- time helpers
ROLL = 17 * 3600     # FX day rolls at 17:00 New York


def tday_of(t):
    return (t - ROLL) // 86400


def clock_min(t):
    return (t % 86400) // 60


def resample(m1, sec, offset=0):
    """Bars keyed by open time. offset shifts the bucket grid (e.g. ROLL for daily bars)."""
    t = m1["t"]
    b = ((t - offset) // sec) * sec + offset
    starts = np.r_[0, np.flatnonzero(np.diff(b)) + 1]
    ends = np.r_[starts[1:], len(t)]
    o = m1["o"][starts]
    h = np.maximum.reduceat(m1["h"], starts)
    l = np.minimum.reduceat(m1["l"], starts)
    c = m1["c"][ends - 1]
    bt = b[starts]
    nxt = ends                      # first 1m index AFTER this bar = activation index for orders
    return {"t": bt, "o": o, "h": h, "l": l, "c": c, "i0": starts, "nxt": nxt, "sec": sec}


# ---------------------------------------------------------------- indicators
def sma(x, n):
    return pd.Series(x).rolling(n, min_periods=n).mean().values


def ema(x, n):
    return pd.Series(x).ewm(span=n, adjust=False, min_periods=n).mean().values


def atr(h, l, c, n=14):
    pc = np.r_[np.nan, c[:-1]]
    tr = np.nanmax(np.vstack([h - l, np.abs(h - pc), np.abs(l - pc)]), axis=0)
    return pd.Series(tr).ewm(alpha=1 / n, adjust=False, min_periods=n).mean().values


def rsi(c, n):
    d = np.diff(c, prepend=np.nan)
    up = pd.Series(np.where(d > 0, d, 0.0)).ewm(alpha=1 / n, adjust=False, min_periods=n).mean()
    dn = pd.Series(np.where(d < 0, -d, 0.0)).ewm(alpha=1 / n, adjust=False, min_periods=n).mean()
    return (100 - 100 / (1 + up / dn.replace(0, np.nan))).fillna(100).values


def adx(h, l, c, n=14):
    up = np.diff(h, prepend=np.nan); dn = -np.diff(l, prepend=np.nan)
    pdm = np.where((up > dn) & (up > 0), up, 0.0); ndm = np.where((dn > up) & (dn > 0), dn, 0.0)
    a = atr(h, l, c, n)
    pdi = 100 * pd.Series(pdm).ewm(alpha=1 / n, adjust=False, min_periods=n).mean().values / a
    ndi = 100 * pd.Series(ndm).ewm(alpha=1 / n, adjust=False, min_periods=n).mean().values / a
    dx = 100 * np.abs(pdi - ndi) / (pdi + ndi)
    return pd.Series(dx).ewm(alpha=1 / n, adjust=False, min_periods=n).mean().values, pdi, ndi


@njit(cache=True)
def _swings(h, l, k):
    n = len(h)
    sh = np.zeros(n, np.bool_); sl = np.zeros(n, np.bool_)
    for j in range(k, n - k):
        mx = h[j]; mn = l[j]; okh = True; okl = True
        for q in range(j - k, j + k + 1):
            if h[q] > mx:
                okh = False
            if l[q] < mn:
                okl = False
        if okh and h[j] > h[j - 1]:
            sh[j] = True
        if okl and l[j] < l[j - 1]:
            sl[j] = True
    return sh, sl


def swings(h, l, k=1):
    """Fractal swing flags: sh[j] True if h[j] is the max of h[j-k..j+k] (confirmed at bar j+k)."""
    return _swings(np.asarray(h, np.float64), np.asarray(l, np.float64), k)


# ---------------------------------------------------------------- engine
@njit(cache=True)
def simulate(o, h, l, c, sp, act, side, otype, price, sl, tp, expiry, texit, tp1R, frac1, beR, min_risk_sp):
    """Order types: 0 market at open of bar act, 1 limit, 2 stop. Prices in BID terms except entries
    (long fills at ask). Returns per order: status, fill idx, entry, exit idx, R.
    status: 0 not filled / cancelled, 1 target, 2 stop, 3 time exit, 4 skipped (busy or bad risk), 5 BE stop"""
    N = len(o); n = len(act)
    st = np.zeros(n, np.int64); fi_out = np.full(n, -1, np.int64); ex_out = np.full(n, -1, np.int64)
    ep_out = np.full(n, np.nan); R_out = np.full(n, np.nan); risk_out = np.full(n, np.nan)
    free_at = -1
    for k in range(n):
        a = act[k]
        if a < free_at or a >= N - 1:
            st[k] = 4; continue
        s = side[k]
        filled = False; fi = -1; ep = 0.0
        if otype[k] == 0:
            fi = a; ep = o[a] + (sp[a] if s > 0 else 0.0); filled = True
        else:
            last = min(expiry[k], N - 1)
            for i in range(a, last + 1):
                if s > 0:
                    if otype[k] == 1:
                        if l[i] + sp[i] <= price[k]:
                            fi = i; ep = min(price[k], o[i] + sp[i]); filled = True; break
                    else:
                        if h[i] + sp[i] >= price[k]:
                            fi = i; ep = max(price[k], o[i] + sp[i]); filled = True; break
                    if not np.isnan(tp[k]) and h[i] >= tp[k]:
                        break
                    if l[i] <= sl[k]:
                        break
                else:
                    if otype[k] == 1:
                        if h[i] >= price[k]:
                            fi = i; ep = max(price[k], o[i]); filled = True; break
                    else:
                        if l[i] <= price[k]:
                            fi = i; ep = min(price[k], o[i]); filled = True; break
                    if not np.isnan(tp[k]) and l[i] + sp[i] <= tp[k]:
                        break
                    if h[i] + sp[i] >= sl[k]:
                        break
        if not filled:
            st[k] = 0; continue
        if fi < free_at:
            st[k] = 4; continue
        risk = (ep - sl[k]) * s
        if risk <= min_risk_sp * sp[fi] or risk <= 0:
            st[k] = 4; continue
        if not np.isnan(tp[k]) and (tp[k] - ep) * s <= 0:
            st[k] = 4; continue
        cur = sl[k]; rem = 1.0; real = 0.0; done1 = False; status = 3; xi = N - 1
        tp1px = ep + s * tp1R[k] * risk
        bepx = ep + s * beR[k] * risk
        moved = False
        exited = False
        for i in range(fi, N):
            if i >= texit[k] and i > fi:
                px = o[i] if s > 0 else o[i] + sp[i]
                real += rem * (px - ep) * s / risk; rem = 0.0; status = 3; xi = i; exited = True; break
            if s > 0:
                hit = l[i] <= cur
                px = min(cur, o[i]) if i > fi else cur
            else:
                hit = h[i] + sp[i] >= cur
                px = max(cur, o[i] + sp[i]) if i > fi else cur
            if hit:
                real += rem * (px - ep) * s / risk; rem = 0.0
                status = 5 if moved or done1 else 2
                xi = i; exited = True; break
            if i == fi and otype[k] != 0:
                continue
            if s > 0:
                fav = h[i]
            else:
                fav = l[i] + sp[i]
            if tp1R[k] > 0 and not done1 and (fav - tp1px) * s >= 0:
                real += frac1[k] * tp1R[k]; rem -= frac1[k]; done1 = True; cur = ep
            if not np.isnan(tp[k]) and (fav - tp[k]) * s >= 0:
                real += rem * (tp[k] - ep) * s / risk; rem = 0.0; status = 1; xi = i; exited = True; break
            if beR[k] > 0 and not moved and (fav - bepx) * s >= 0:
                cur = ep; moved = True
        if not exited:
            px = c[N - 1]
            real += rem * (px - ep) * s / risk; xi = N - 1
        st[k] = status; fi_out[k] = fi; ex_out[k] = xi; ep_out[k] = ep; R_out[k] = real; risk_out[k] = risk
        free_at = xi + 1
    return st, fi_out, ep_out, ex_out, R_out, risk_out


ORDER_COLS = ["act", "side", "otype", "price", "sl", "tp", "expiry", "texit", "tp1R", "frac1", "beR"]


def make_orders(rows):
    """rows: list of dicts. Missing optional fields get defaults."""
    if not rows:
        return {k: np.zeros(0) for k in ORDER_COLS}
    df = pd.DataFrame(rows)
    for k, v in {"otype": 0, "price": np.nan, "tp": np.nan, "tp1R": 0.0, "frac1": 0.0, "beR": 0.0}.items():
        if k not in df:
            df[k] = v
    df = df.sort_values("act", kind="stable").reset_index(drop=True)
    df["expiry"] = np.minimum(df["expiry"], df["texit"] - 1)
    out = {}
    for k in ORDER_COLS:
        dt = np.int64 if k in ("act", "side", "otype", "expiry", "texit") else np.float64
        out[k] = df[k].values.astype(dt)
    return out


def run_orders(bars, sp, od, min_risk_sp=1.5):
    if len(od["act"]) == 0:
        return pd.DataFrame(columns=["fi", "xi", "side", "R", "status", "entry", "risk", "tpR", "hold", "t"])
    st, fi, ep, xi, R, risk = simulate(bars["o"], bars["h"], bars["l"], bars["c"], sp, od["act"], od["side"],
                                       od["otype"], od["price"], od["sl"], od["tp"], od["expiry"], od["texit"],
                                       od["tp1R"], od["frac1"], od["beR"], min_risk_sp)
    m = fi >= 0
    res = pd.DataFrame({"fi": fi[m], "xi": xi[m], "side": od["side"][m], "R": R[m], "status": st[m],
                        "entry": ep[m], "risk": risk[m],
                        "tpR": (od["tp"][m] - ep[m]) * od["side"][m] / risk[m],
                        "hold": od["texit"][m] - fi[m], "tp1R": od["tp1R"][m], "frac1": od["frac1"][m],
                        "beR": od["beR"][m]})
    res["t"] = bars["t"][res.fi.values]
    return res


def random_benchmark(bars, sp, trades, reps=200, window_bars=None, seed=7, min_risk_sp=1.5, keep_side=False):
    """Same count, same time of day (+-60 days), same stop distance (as % of price), same target in R,
    same partial/BE rules and same max holding time -- but a random direction and a market entry.
    Returns array of mean R per rep and pooled R list for split stats."""
    if len(trades) == 0:
        return np.zeros((0, 4))
    rng = np.random.default_rng(seed)
    t = bars["t"]; o = bars["o"]; N = len(t)
    fi = trades.fi.values; riskfrac = (trades.risk / trades.entry).values
    tpR = trades.tpR.values; hold = np.clip(trades.hold.values, 1, None)
    tp1R = trades.tp1R.values; frac1 = trades.frac1.values; beR = trades.beR.values
    daily = window_bars is not None
    means = []
    for r in range(reps):
        if daily:
            off = rng.integers(-window_bars, window_bars + 1, len(fi))
            idx = np.clip(fi + off, 0, N - 2)
        else:
            d = rng.integers(1, 61, len(fi)) * rng.choice([-1, 1], len(fi))
            idx = np.clip(np.searchsorted(t, t[fi] + d * 86400), 0, N - 2)
        s = trades.side.values.astype(np.int64) if keep_side else rng.choice([-1, 1], len(fi))
        ep = o[idx] + np.where(s > 0, sp[idx], 0.0)
        rk = riskfrac * ep
        sl_ = ep - s * rk
        tp_ = np.where(np.isnan(tpR), np.nan, ep + s * tpR * rk)
        order = np.argsort(idx, kind="stable")
        od = {"act": idx[order].astype(np.int64), "side": s[order].astype(np.int64),
              "otype": np.zeros(len(fi), np.int64), "price": np.full(len(fi), np.nan),
              "sl": sl_[order], "tp": tp_[order], "expiry": idx[order].astype(np.int64),
              "texit": (idx + hold)[order].astype(np.int64), "tp1R": tp1R[order], "frac1": frac1[order],
              "beR": beR[order]}
        st, f2, e2, x2, R2, _ = simulate(o, bars["h"], bars["l"], bars["c"], sp, od["act"], od["side"], od["otype"],
                                         od["price"], od["sl"], od["tp"], od["expiry"], od["texit"], od["tp1R"],
                                         od["frac1"], od["beR"], min_risk_sp)
        m = f2 >= 0
        yr = year_of(t[f2[m]]); R2 = R2[m]
        means.append([R2.mean() if len(R2) else np.nan] +
                     [R2[sel].mean() if sel.sum() else np.nan for sel in
                      ((yr <= 2020), (yr >= 2021), (yr >= 2025))])
    return np.array(means)


# ---------------------------------------------------------------- metrics
def year_of(t):
    return pd.to_datetime(t, unit="s").year.values


def stats(R, risk_pct=1.0, start=10_000):
    R = np.asarray(R, float)
    n = len(R)
    if n == 0:
        return dict(trades=0, win=np.nan, avgR=np.nan, pf=np.nan, mdd=np.nan, net=np.nan, t=np.nan)
    eq = start * np.cumprod(1 + risk_pct / 100 * R)
    peak = np.maximum.accumulate(np.r_[start, eq])[1:]
    mdd = ((peak - eq) / peak).max() * 100
    pos = R[R > 0].sum(); neg = -R[R < 0].sum()
    return dict(trades=n, win=(R > 0).mean() * 100, avgR=R.mean(), pf=pos / neg if neg > 0 else np.inf,
                mdd=mdd, net=(eq[-1] / start - 1) * 100,
                t=R.mean() / R.std(ddof=1) * np.sqrt(n) if n > 2 and R.std() > 0 else np.nan)
