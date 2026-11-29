"""Mechanical versions of popular retail educators' strategies (round 4).
Every function returns a list of order dicts for common.make_orders, executed on 1-minute bars.
All times are New York wall-clock. The full spec + sources for each one is in TRADER_STRATEGIES.md.
"""
import numpy as np
import pandas as pd

from common import (ROLL, resample, tday_of, clock_min, sma, ema, atr, rsi, adx, swings)


def hm(h, m=0):
    return h * 60 + m


class Ctx:
    def __init__(self, sym, m1, sp):
        self.sym, self.m1, self.sp = sym, m1, sp
        self.t1 = m1["t"]
        self.b5 = resample(m1, 300)
        self.b15 = resample(m1, 900)
        self.h1 = resample(m1, 3600)
        self.h4 = resample(m1, 14400, offset=ROLL % 14400)
        self.d1 = resample(m1, 86400, offset=ROLL)
        d = self.d1
        d["tday"] = tday_of(d["t"])
        # drop thin "days" (weekend stubs)
        cnt = np.diff(np.r_[d["i0"], len(self.t1)])
        d["n1"] = cnt
        d["atr"] = atr(d["h"], d["l"], d["c"], 14)
        self.dmap = {td: i for i, td in enumerate(d["tday"])}
        for b in (self.b5, self.b15, self.h1, self.h4):
            b["tday"] = tday_of(b["t"]); b["cm"] = clock_min(b["t"])
        self._swing_cache = {}
        self.fx = sym in ("EURUSD", "GBPUSD", "USDJPY")
        self.pip = 0.01 if sym == "USDJPY" else 0.0001

    # ----- time helpers
    def T(self, D, minute):
        """epoch (NY wall) of clock `minute` inside trading day D (17:00 -> 17:00)."""
        return (D * 86400 if minute >= 1020 else (D + 1) * 86400) + minute * 60

    def i1(self, T):
        return int(np.searchsorted(self.t1, T))

    def rng_idx(self, b, D, m0, m1_):
        T0, T1 = self.T(D, m0), self.T(D, m1_)
        return int(np.searchsorted(b["t"], T0)), int(np.searchsorted(b["t"], T1))

    def hl(self, b, D, m0, m1_):
        a, z = self.rng_idx(b, D, m0, m1_)
        if z - a < 2:
            return None
        return b["h"][a:z].max(), b["l"][a:z].min()

    def prev_day(self, D):
        i = self.dmap.get(D)
        if i is None or i < 1:
            return None
        j = i - 1
        while j > 0 and self.d1["n1"][j] < 200:
            j -= 1
        return self.d1["h"][j], self.d1["l"][j], self.d1["atr"][j]

    def swing_arrays(self, b, k, key):
        """last confirmed swing high/low price and index as of each bar's close."""
        if key in self._swing_cache:
            return self._swing_cache[key]
        sh, sl = swings(b["h"], b["l"], k)
        n = len(b["h"])
        lsh = np.full(n, np.nan); lsl = np.full(n, np.nan); ish = np.full(n, -1); isl = np.full(n, -1)
        ph = np.flatnonzero(sh); pl = np.flatnonzero(sl)
        a = pd.Series(np.nan, index=range(n)); a.iloc[(ph + k)[ph + k < n]] = b["h"][ph[ph + k < n]]
        lsh = a.ffill().values
        a = pd.Series(np.nan, index=range(n)); a.iloc[(pl + k)[pl + k < n]] = b["l"][pl[pl + k < n]]
        lsl = a.ffill().values
        a = pd.Series(np.nan, index=range(n)); a.iloc[(ph + k)[ph + k < n]] = ph[ph + k < n]
        ish = a.ffill().fillna(-1).values.astype(int)
        a = pd.Series(np.nan, index=range(n)); a.iloc[(pl + k)[pl + k < n]] = pl[pl + k < n]
        isl = a.ffill().fillna(-1).values.astype(int)
        out = (sh, sl, lsh, lsl, ish, isl)
        self._swing_cache[key] = out
        return out

    def days(self, b):
        return np.unique(b["tday"])


def dedupe(rows):
    seen = set(); out = []
    for r in rows:
        key = (r["act"], r["side"], round(r["sl"], 10))
        if key not in seen:
            seen.add(key); out.append(r)
    return out


def liq_target(s, entry, risk, levels, min_r=1.0, fallback=2.0):
    """Nearest 'opposing liquidity' level at least min_r R away; else fallback R."""
    best = None
    for L in levels:
        if L is None or np.isnan(L):
            continue
        d = (L - entry) * s
        if d >= min_r * risk and (best is None or d < (best - entry) * s):
            best = L
    return best if best is not None else entry + s * fallback * risk


def unswept_swings(b, k_now, lookback, s, ish_flags):
    """Prices of swing highs (s=+1) / lows (s=-1) in the last `lookback` bars not yet traded through."""
    a = max(0, k_now - lookback)
    idx = np.flatnonzero(ish_flags[a:k_now - 1]) + a
    out = []
    for p in idx:
        if s > 0:
            if b["h"][p] > b["h"][p + 1:k_now + 1].max():
                out.append(b["h"][p])
        else:
            if b["l"][p] < b["l"][p + 1:k_now + 1].min():
                out.append(b["l"][p])
    return out


# =====================================================================================
# 1. ICT Silver Bullet
def ict_silver_bullet(c: Ctx):
    b = c.b5; o, h, l, cl = b["o"], b["h"], b["l"], b["c"]
    sh, sl, lsh, lsl, _, _ = c.swing_arrays(b, 1, "b5k1")
    rows = []
    for D in c.days(b):
        for (w0, w1) in ((hm(3), hm(4)), (hm(10), hm(11)), (hm(14), hm(15))):
            a, z = c.rng_idx(b, D, w0, w1)
            for k in range(max(a, 2), z):
                if k - 3 < 0:
                    continue
                s = 0
                if l[k] > h[k - 2] and cl[k - 1] > lsh[k - 2]:
                    s = 1; zone_hi, zone_lo = l[k], h[k - 2]; stop = l[k - 2]
                elif h[k] < l[k - 2] and cl[k - 1] < lsl[k - 2]:
                    s = -1; zone_hi, zone_lo = l[k - 2], h[k]; stop = h[k - 2]
                if s == 0:
                    continue
                entry = (zone_hi + zone_lo) / 2
                risk = (entry - stop) * s
                if risk <= 0:
                    continue
                lv = unswept_swings(b, k, 288, s, sh if s > 0 else sl)
                tp = liq_target(s, entry, risk, lv)
                rows.append(dict(act=b["nxt"][k], side=s, otype=1, price=entry, sl=stop, tp=tp,
                                 expiry=c.i1(c.T(D, w1)) - 1, texit=c.i1(c.T(D, w1 + 60))))
                break
    return rows


# 2. ICT 2022 mentorship model
def ict_2022(c: Ctx):
    b = c.b5; o, h, l, cl = b["o"], b["h"], b["l"], b["c"]
    _, _, lsh, lsl, _, _ = c.swing_arrays(b, 1, "b5k1")
    rows = []
    for D in c.days(b):
        pd_ = c.prev_day(D); asia = c.hl(b, D, hm(19), 1439)
        if pd_ is None or asia is None:
            continue
        lon = c.hl(b, D, hm(2), hm(5))
        for (k0, k1, use_lon) in ((hm(2), hm(5), False), (hm(8, 30), hm(11), True)):
            hiL = [asia[0], pd_[0]] + ([lon[0]] if use_lon and lon else [])
            loL = [asia[1], pd_[1]] + ([lon[1]] if use_lon and lon else [])
            a, z = c.rng_idx(b, D, k0, k1)
            sweep_k, s, ext = None, 0, None
            for k in range(a, z):
                if sweep_k is None:
                    prev_h = h[a:k].max() if k > a else -np.inf
                    prev_l = l[a:k].min() if k > a else np.inf
                    if any(h[k] > x >= prev_h for x in hiL):
                        sweep_k, s, ext = k, -1, h[k]
                    elif any(l[k] < x <= prev_l for x in loL):
                        sweep_k, s, ext = k, 1, l[k]
                    continue
                ext = max(ext, h[k]) if s < 0 else min(ext, l[k])
                if k - sweep_k > 12:
                    sweep_k = None; continue
                mss = (s < 0 and cl[k] < lsl[k - 1]) or (s > 0 and cl[k] > lsh[k - 1])
                if not mss:
                    continue
                fvg = None
                for j in range(k, sweep_k + 1, -1):
                    if s < 0 and h[j] < l[j - 2]:
                        fvg = h[j]; break
                    if s > 0 and l[j] > h[j - 2]:
                        fvg = l[j]; break
                if fvg is None:
                    break
                risk = (fvg - ext) * s
                if risk <= 0:
                    break
                tp = liq_target(s, fvg, risk, (loL if s < 0 else hiL))
                rows.append(dict(act=b["nxt"][k], side=s, otype=1, price=fvg, sl=ext, tp=tp,
                                 expiry=c.i1(c.T(D, k1)) - 1, texit=c.i1(c.T(D, hm(16)))))
                break
    return rows


# 3. ICT Judas swing
def ict_judas(c: Ctx):
    b = c.b5; o, h, l, cl = b["o"], b["h"], b["l"], b["c"]
    rows = []
    for D in c.days(b):
        asia = c.hl(b, D, hm(19), 1439)
        a, z = c.rng_idx(b, D, 0, hm(5))
        if asia is None or z - a < 10:
            continue
        mo = o[a]; took_hi = took_lo = False; hi = -np.inf; lo = np.inf
        for k in range(a, z):
            hi = max(hi, h[k]); lo = min(lo, l[k])
            took_hi |= h[k] > asia[0]; took_lo |= l[k] < asia[1]
            s = 0
            if took_hi and not took_lo and cl[k] < mo:
                s, stop, lv = -1, hi, [asia[1]]
            elif took_lo and not took_hi and cl[k] > mo:
                s, stop, lv = 1, lo, [asia[0]]
            if s:
                e = cl[k]; risk = (e - stop) * s
                if risk > 0:
                    rows.append(dict(act=b["nxt"][k], side=s, sl=stop, tp=liq_target(s, e, risk, lv),
                                     expiry=b["nxt"][k], texit=c.i1(c.T(D, hm(12)))))
                break
    return rows


# 4. TJR (sweep 9:30-9:50 -> 5m BOS -> FVG / equilibrium retrace, entries to 10:30)
def tjr(c: Ctx):
    b = c.b5; o, h, l, cl = b["o"], b["h"], b["l"], b["c"]
    _, _, lsh, lsl, _, _ = c.swing_arrays(b, 1, "b5k1")
    rows = []
    for D in c.days(b):
        pd_ = c.prev_day(D); asia = c.hl(b, D, hm(19), 1439); lon = c.hl(b, D, hm(2), hm(5))
        if pd_ is None or asia is None or lon is None:
            continue
        hiL = [asia[0], lon[0], pd_[0]]; loL = [asia[1], lon[1], pd_[1]]
        a, z = c.rng_idx(b, D, hm(9, 30), hm(10, 30))
        sw_end = c.rng_idx(b, D, hm(9, 30), hm(9, 50))[1]
        s = 0; ext = None; sk = None
        for k in range(a, z):
            if s == 0:
                if k >= sw_end:
                    break
                if any(h[k] > x for x in hiL):
                    s, ext, sk = -1, h[k], k
                elif any(l[k] < x for x in loL):
                    s, ext, sk = 1, l[k], k
                continue
            ext = max(ext, h[k]) if s < 0 else min(ext, l[k])
            bos = (s < 0 and cl[k] < lsl[k - 1]) or (s > 0 and cl[k] > lsh[k - 1])
            if not bos:
                continue
            ent = None
            for j in range(k, sk + 1, -1):
                if s < 0 and h[j] < l[j - 2]:
                    ent = h[j]; break
                if s > 0 and l[j] > h[j - 2]:
                    ent = l[j]; break
            if ent is None:
                leg_end = l[sk:k + 1].min() if s < 0 else h[sk:k + 1].max()
                ent = (ext + leg_end) / 2
            risk = (ent - ext) * s
            if risk > 0:
                tp = liq_target(s, ent, risk, loL if s < 0 else hiL, min_r=1.5, fallback=2.0)
                rows.append(dict(act=b["nxt"][k], side=s, otype=1, price=ent, sl=ext, tp=tp,
                                 expiry=c.i1(c.T(D, hm(10, 30))) - 1, texit=c.i1(c.T(D, hm(16))),
                                 tp1R=1.0, frac1=0.5))
            break
    return rows


# 5. Powell Trades 10 AM model
def powell_10am(c: Ctx):
    m = c.m1; o, h, l, cl = m["o"], m["h"], m["l"], m["c"]
    rows = []
    for D in c.days(c.b5):
        pd_ = c.prev_day(D)
        if pd_ is None or not np.isfinite(pd_[2]):
            continue
        A = pd_[2]; manip, wick = 0.025 * A, 0.015 * A
        a = c.i1(c.T(D, hm(10))); z = c.i1(c.T(D, hm(12)))
        if z - a < 60:
            continue
        L = o[a]; H = -np.inf; Lo = np.inf; side = 0; below = 0
        for i in range(a, z):
            H = max(H, h[i]); Lo = min(Lo, l[i])
            if side == 0:
                if H - L >= manip:
                    if L - Lo >= wick:
                        break
                    side = -1
                elif L - Lo >= manip:
                    if H - L >= wick:
                        break
                    side = 1
                continue
            below = below + 1 if (cl[i] - L) * side > 0 else 0
            five_ok = ((m["t"][i] + 60) % 300 == 0) and (cl[i] - L) * side > 0
            if below >= 2 and five_ok:
                stop = H if side < 0 else Lo
                risk = (L - stop) * side
                if risk > 0:
                    rows.append(dict(act=i + 1, side=side, otype=1, price=L, sl=stop, tp=L + side * 5 * risk,
                                     expiry=z - 1, texit=c.i1(c.T(D, hm(16)))))
                break
    return rows


# 6. Andrew Aziz / Zarattini 5-min ORB
def aziz_orb(c: Ctx):
    b = c.b5; rows = []
    for D in c.days(b):
        a, z = c.rng_idx(b, D, hm(9, 30), hm(9, 35))
        if z - a != 1:
            continue
        k = a; o, cl = b["o"][k], b["c"][k]
        if cl == o:
            continue
        s = 1 if cl > o else -1
        stop = b["l"][k] if s > 0 else b["h"][k]
        e = cl; risk = (e - stop) * s
        if risk <= 0:
            continue
        rows.append(dict(act=b["nxt"][k], side=s, sl=stop, tp=e + s * 10 * risk, expiry=b["nxt"][k],
                         texit=c.i1(c.T(D, hm(16)))))
    return rows


# 7. JDun 15-min ORB break -> retest
def jdun_orb(c: Ctx):
    b = c.b5; o, h, l, cl = b["o"], b["h"], b["l"], b["c"]; rows = []
    for D in c.days(b):
        orr = c.hl(b, D, hm(9, 30), hm(9, 45))
        on = c.hl(b, D, hm(18), hm(9, 30)); pd_ = c.prev_day(D)
        if orr is None or on is None or pd_ is None:
            continue
        a, z = c.rng_idx(b, D, hm(9, 45), hm(12))
        brk = 0
        for k in range(a, z):
            if brk == 0:
                if cl[k] > orr[0]:
                    brk = 1
                elif cl[k] < orr[1]:
                    brk = -1
                continue
            lvl = orr[0] if brk > 0 else orr[1]
            if brk > 0 and l[k] <= lvl:
                if cl[k] <= lvl:
                    break
                stop = l[k]; s = 1
            elif brk < 0 and h[k] >= lvl:
                if cl[k] >= lvl:
                    break
                stop = h[k]; s = -1
            else:
                continue
            e = cl[k]; risk = (e - stop) * s
            if risk > 0:
                lv = [on[0], pd_[0]] if s > 0 else [on[1], pd_[1]]
                rows.append(dict(act=b["nxt"][k], side=s, sl=stop, tp=liq_target(s, e, risk, lv),
                                 expiry=b["nxt"][k], texit=c.i1(c.T(D, hm(16)))))
            break
    return rows


# 8. Umar Ashraf opening-range break with VWAP hold (TWAP proxy)
def umar_orb_vwap(c: Ctx):
    b = c.b5; o, h, l, cl = b["o"], b["h"], b["l"], b["c"]; rows = []
    for D in c.days(b):
        a, z = c.rng_idx(b, D, hm(9, 30), hm(10, 30))
        if z - a < 10:
            continue
        orh, orl = h[a], l[a]
        tw = np.cumsum(cl[a:z]) / np.arange(1, z - a + 1)
        for k in range(a + 1, z):
            s = 0
            if cl[k] > orh and cl[k] > tw[k - a]:
                s, stop = 1, orl
            elif cl[k] < orl and cl[k] < tw[k - a]:
                s, stop = -1, orh
            if s:
                e = cl[k]; risk = (e - stop) * s
                if risk > 0:
                    rows.append(dict(act=b["nxt"][k], side=s, sl=stop, tp=e + 2 * s * risk, expiry=b["nxt"][k],
                                     texit=c.i1(c.T(D, hm(11, 30)))))
                break
    return rows


def structure_bias(b, k=2):
    """+1 after a close above the last confirmed swing high, -1 after a close below the last swing low."""
    sh, sl = swings(b["h"], b["l"], k)
    n = len(b["c"]); bias = np.zeros(n, int); lh = np.nan; ll = np.nan; cur = 0
    for j in range(n):
        p = j - k
        if p >= 0:
            if sh[p]:
                lh = b["h"][p]
            if sl[p]:
                ll = b["l"][p]
        if not np.isnan(lh) and b["c"][j] > lh:
            cur = 1
        elif not np.isnan(ll) and b["c"][j] < ll:
            cur = -1
        bias[j] = cur
    return bias


def htf_bias_at(c, htf, bias, t_close):
    """bias of the last HTF bar fully closed at time t_close."""
    j = np.searchsorted(htf["t"] + htf["sec"], t_close, "right") - 1
    return bias[j] if j >= 0 else 0


# 9. Casper SMC order block + confirmation
def casper_smc(c: Ctx):
    b = c.b15; o, h, l, cl = b["o"], b["h"], b["l"], b["c"]; n = len(cl)
    bias4 = structure_bias(c.h4, 2)
    jb = np.searchsorted(c.h4["t"] + c.h4["sec"], b["t"] + b["sec"], "right") - 1
    hb = np.where(jb >= 0, bias4[np.clip(jb, 0, None)], 0)
    sh, sl_, _, _, _, _ = c.swing_arrays(b, 2, "b15k2")
    rows = []; j = 2
    while j < n - 1:
        s = 0
        if hb[j] > 0 and l[j] > h[j - 2]:
            s = 1
        elif hb[j] < 0 and h[j] < l[j - 2]:
            s = -1
        if s == 0:
            j += 1; continue
        ob = None
        for q in range(j - 2, max(j - 6, 0), -1):
            if (s > 0 and cl[q] < o[q]) or (s < 0 and cl[q] > o[q]):
                ob = q; break
        if ob is None:
            j += 1; continue
        obh, obl = h[ob], l[ob]
        tapped = False; ext = None; done = False; k = j
        for k in range(j + 1, min(j + 97, n - 1)):
            if (s > 0 and cl[k] < obl) or (s < 0 and cl[k] > obh):
                break
            if not tapped:
                if (s > 0 and l[k] <= obh) or (s < 0 and h[k] >= obl):
                    tapped = True; ext = l[k] if s > 0 else h[k]
                continue
            ext = min(ext, l[k]) if s > 0 else max(ext, h[k])
            if (s > 0 and cl[k] > obh) or (s < 0 and cl[k] < obl):
                cm = b["cm"][k]
                if hm(2) <= cm < hm(11):
                    stop = min(obl, ext) if s > 0 else max(obh, ext)
                    e = cl[k]; risk = (e - stop) * s
                    if risk > 0:
                        lv = unswept_swings(b, k, 192, s, sh if s > 0 else sl_)
                        tp = liq_target(s, e, risk, lv, min_r=2.0, fallback=3.0)
                        rows.append(dict(act=b["nxt"][k], side=s, sl=stop, tp=tp, expiry=b["nxt"][k],
                                         texit=b["nxt"][min(k + 192, n - 1)]))
                done = True
                break
        j += 1          # every setup is evaluated independently (no skip-ahead: avoids future-dependent selection)
    return dedupe(rows)


# 10. Mentfx ICI (impulse-correction-impulse), E=15m, V=1h, C=daily
def mentfx_ici(c: Ctx):
    b = c.b15; o, h, l, cl = b["o"], b["h"], b["l"], b["c"]; n = len(cl)
    bd = structure_bias(c.d1, 2); bh = structure_bias(c.h1, 2)
    end = b["t"] + b["sec"]
    jd = np.searchsorted(c.d1["t"] + 86400, end, "right") - 1
    jh = np.searchsorted(c.h1["t"] + 3600, end, "right") - 1
    BD = np.where(jd >= 0, bd[np.clip(jd, 0, None)], 0); BH = np.where(jh >= 0, bh[np.clip(jh, 0, None)], 0)
    sh, sl_, lsh, lsl, _, _ = c.swing_arrays(b, 2, "b15k2")
    rows = []; k = 3
    while k < n - 3:
        s = 0
        if BD[k] > 0 and BH[k] > 0 and cl[k] > lsh[k - 1] and cl[k - 1] <= lsh[k - 1]:
            s = 1
        elif BD[k] < 0 and BH[k] < 0 and cl[k] < lsl[k - 1] and cl[k - 1] >= lsl[k - 1]:
            s = -1
        if s == 0:
            k += 1; continue
        found = None
        for q in range(k + 1, min(k + 40, n - 3)):
            p = q - 2
            if p <= k:
                continue
            if (s > 0 and sl_[p]) or (s < 0 and sh[p]):
                imp = h[k:q + 1].max() if s > 0 else l[k:q + 1].min()
                corr = l[p] if s > 0 else h[p]
                found = (q, imp, corr); break
            if (s > 0 and cl[q] < l[k]) or (s < 0 and cl[q] > h[k]):
                break
        if found is None:
            k += 1; continue
        q, imp, corr = found
        risk = (imp - corr) * s
        if risk > 0:
            rows.append(dict(act=b["nxt"][q], side=s, otype=2, price=imp, sl=corr, tp=imp + 3 * s * risk,
                             expiry=b["nxt"][min(q + 32, n - 1)], texit=b["nxt"][min(q + 32 + 288, n - 1)], beR=1.0))
        k += 1
    return dedupe(rows)


# 11. Waqar Asim London / NY one-hour windows, 1m inducement + MSB, 5-pip stop, 50% @3R / 50% @10R
def waqar(c: Ctx):
    m = c.m1; o, h, l, cl = m["o"], m["h"], m["l"], m["c"]; rows = []
    H1 = c.h1
    for D in c.days(c.b5):
        for (w0, w1) in ((hm(3), hm(4)), (hm(9), hm(10))):
            a = c.i1(c.T(D, w0)); z = c.i1(c.T(D, w1))
            if z - a < 40:
                continue
            j = np.searchsorted(H1["t"], m["t"][a]) - 1
            if j < 24:
                continue
            rh, rl = H1["h"][j - 23:j + 1].max(), H1["l"][j - 23:j + 1].min(); mid = (rh + rl) / 2
            lo_a = max(a - 30, 0)
            hh, ll_ = h[lo_a:z], l[lo_a:z]
            shf, slf = swings(hh, ll_, 2)
            swept = 0; last_sh = np.nan; last_sl = np.nan
            for i in range(a, z):
                r = i - lo_a
                if r - 2 >= 0:
                    if shf[r - 2]:
                        last_sh = hh[r - 2]
                    if slf[r - 2]:
                        last_sl = ll_[r - 2]
                if np.isnan(last_sh) or np.isnan(last_sl):
                    continue
                if swept == 0:
                    if cl[i] < mid and l[i] < last_sl:
                        swept = 1
                    elif cl[i] > mid and h[i] > last_sh:
                        swept = -1
                    continue
                if (swept > 0 and cl[i] > last_sh) or (swept < 0 and cl[i] < last_sl):
                    s = swept; e = cl[i]
                    dist = 5 * c.pip if c.fx else 0.00045 * e
                    stop = e - s * dist
                    rows.append(dict(act=i + 1, side=s, sl=stop, tp=e + s * 10 * dist, expiry=i + 1,
                                     texit=c.i1(c.T(D, hm(16))), tp1R=3.0, frac1=0.5))
                    break
    return rows


# 12. Tori Trades trendline break (4H)
def tori_trendline(c: Ctx):
    b = c.h4; o, h, l, cl, t = b["o"], b["h"], b["l"], b["c"], b["t"]; n = len(cl)
    A = atr(h, l, cl, 14)
    sh, sl_ = swings(h, l, 3)
    rows = []; lines = []   # (dir, p1, p2, slope, touches)
    piv_h, piv_l = [], []
    used = set()
    for x in range(n):
        p = x - 3
        if p >= 0 and (sh[p] or sl_[p]):
            for kind, lst in ((1, piv_h), (-1, piv_l)):
                if (kind == 1 and not sh[p]) or (kind == -1 and not sl_[p]):
                    continue
                lst.append(p)
                del lst[:-12]
                yv = h if kind == 1 else l
                for p1 in lst[:-1]:
                    slope = (yv[p] - yv[p1]) / (p - p1)
                    if (kind == 1 and slope >= 0) or (kind == -1 and slope <= 0):
                        continue
                    seg = np.arange(p1, x)
                    line = yv[p1] + slope * (seg - p1)
                    if kind == 1 and (cl[p1:x] > line + 1e-12).any():
                        continue
                    if kind == -1 and (cl[p1:x] < line - 1e-12).any():
                        continue
                    tol = 0.2 * A[p] if np.isfinite(A[p]) else 0
                    touches = [q for q in lst if q >= p1 and abs(yv[q] - (yv[p1] + slope * (q - p1))) <= tol]
                    ok = len(touches) >= 3 and all(np.diff(touches) >= 6)
                    if ok and (kind, p1, p) not in used:
                        lines.append((kind, p1, p, slope, yv[p1]))
        if x < 15 or not lines:
            continue
        keep = []; sig = None
        for (kind, p1, p2, slope, y1) in lines:
            yx = y1 + slope * (x - p1)
            if kind == 1 and cl[x] > yx:
                if t[x] - t[p1] >= 21 * 86400 and sig is None:
                    sig = (1, (kind, p1, p2))
                used.add((kind, p1, p2)); continue
            if kind == -1 and cl[x] < yx:
                if t[x] - t[p1] >= 21 * 86400 and sig is None:
                    sig = (-1, (kind, p1, p2))
                used.add((kind, p1, p2)); continue
            if x - p2 < 400:
                keep.append((kind, p1, p2, slope, y1))
        lines = keep
        if sig and x + 1 < n:
            s = sig[0]; e = cl[x]
            stop = l[max(0, x - 11):x + 1].min() if s > 0 else h[max(0, x - 11):x + 1].max()
            risk = (e - stop) * s
            if risk > 0:
                rows.append(dict(act=b["nxt"][x], side=s, sl=stop, tp=e + 2 * s * risk, expiry=b["nxt"][x],
                                 texit=b["nxt"][min(x + 120, n - 1)]))
    return rows


# ---------------------------------------------------------------- daily helpers
def day_start_i1(c, j):
    """1m index of the first bar of daily bar j."""
    return int(c.d1["i0"][j]) if j < len(c.d1["i0"]) else len(c.t1) - 1


def first_cross(c, a, z, level, s, ask=True):
    """first 1m index in [a,z) where an ask (s>0, high+spread >= level) / bid (s<0, low <= level) trades through."""
    m = c.m1
    if s > 0:
        w = np.flatnonzero(m["h"][a:z] + (c.sp[a:z] if ask else 0) >= level)
    else:
        w = np.flatnonzero(m["l"][a:z] <= level)
    return a + int(w[0]) if len(w) else None


def valid_days(c):
    return np.flatnonzero(c.d1["n1"] >= 300)


# 13. Qullamaggie breakout (long only)
def qullamaggie(c: Ctx):
    d = c.d1; o, h, l, cl = d["o"], d["h"], d["l"], d["c"]; n = len(cl)
    adr = pd.Series(h / l - 1).rolling(20).mean().values
    s10, s20 = sma(cl, 10), sma(cl, 20)
    rows = []; j = 70
    vd = set(valid_days(c))
    while j < n - 1:
        p = j - 1
        if j not in vd or not np.isfinite(adr[p]):
            j += 1; continue
        base_low = l[p - 63:p - 19].min()
        move = cl[p] / base_low - 1
        rng = h[p - 9:p + 1].max() / l[p - 9:p + 1].min() - 1
        if move >= 6 * adr[p] and rng <= 3 * adr[p] and cl[p] > s10[p] > s20[p]:
            lvl = h[p - 9:p + 1].max()
            a = day_start_i1(c, j); z = day_start_i1(c, j + 1)
            fi = first_cross(c, a, z, lvl, 1)
            if fi is not None and fi + 1 < z:
                lod = c.m1["l"][a:fi + 1].min()
                e = lvl
                stop = max(lod, e - adr[p] * e)
                ex = None
                for q in range(j, n):
                    if cl[q] < s10[q]:
                        ex = q; break
                texit = day_start_i1(c, ex + 1) if ex is not None else len(c.t1) - 1
                rows.append(dict(act=fi + 1, side=1, sl=stop, expiry=fi + 1, texit=max(texit, fi + 2)))
                j = (ex + 1) if ex is not None else n
                continue
        j += 1
    return rows


# 14. Linda Raschke Turtle Soup (daily setup, intraday execution, exit at the close of day 3)
def turtle_soup(c: Ctx):
    d = c.d1; h, l = d["h"], d["l"]; n = len(h); rows = []
    vd = valid_days(c); vset = set(vd)
    for j in vd:
        if j < 25 or j + 3 >= n:
            continue
        for s in (1, -1):
            win = l[j - 20:j] if s > 0 else h[j - 20:j]
            q = int(np.argmin(win) if s > 0 else np.argmax(win)) + j - 20
            if j - q < 4:
                continue
            lvl = win.min() if s > 0 else win.max()
            a = day_start_i1(c, j); z = day_start_i1(c, j + 1)
            brk = first_cross(c, a, z, lvl - (1e-9 if s > 0 else -1e-9), -s, ask=False)
            if brk is None:
                continue
            fi = first_cross(c, brk + 1, z, lvl, s)
            if fi is None or fi + 1 >= z:
                continue
            ext = c.m1["l"][a:fi + 1].min() if s > 0 else c.m1["h"][a:fi + 1].max()
            ex_day = min(j + 3, n - 1)
            rows.append(dict(act=fi + 1, side=s, sl=ext, expiry=fi + 1, texit=day_start_i1(c, ex_day)))
    return rows


# 15. Linda Raschke Holy Grail
def holy_grail(c: Ctx):
    d = c.d1; o, h, l, cl = d["o"], d["h"], d["l"], d["c"]; n = len(cl)
    ad, pdi, ndi = adx(h, l, cl, 14); e20 = ema(cl, 20); rows = []
    for j in valid_days(c):
        p = j - 1
        if p < 40 or j + 1 >= n or not np.isfinite(ad[p]):
            continue
        # Raschke: ADX(14) > 30 and (initially) rising -> ADX > 30 now and it rose above 30 within the last 10 bars
        if not (ad[p] > 30 and any(ad[q] > 30 and ad[q] > ad[q - 1] for q in range(p - 10, p + 1))):
            continue
        s = 1 if pdi[p] > ndi[p] else -1
        if s > 0 and not (l[p] <= e20[p]):
            continue
        if s < 0 and not (h[p] >= e20[p]):
            continue
        lvl = h[p] if s > 0 else l[p]
        stop = l[p] if s > 0 else h[p]
        tgt = h[j - 20:j].max() if s > 0 else l[j - 20:j].min()
        if (tgt - lvl) * s <= 0:
            continue
        a = day_start_i1(c, j); z = day_start_i1(c, j + 1)
        fi = first_cross(c, a, z, lvl, s)
        if fi is None or fi + 1 >= z:
            continue
        rows.append(dict(act=fi + 1, side=s, sl=stop, tp=tgt, expiry=fi + 1,
                         texit=day_start_i1(c, min(j + 20, n - 1))))
    return rows


# 16. Larry Williams volatility breakout, first profitable open exit
def lw_vol_breakout(c: Ctx):
    d = c.d1; o, h, l, cl = d["o"], d["h"], d["l"], d["c"]; n = len(cl); rows = []
    vd = valid_days(c)
    for j in vd:
        if j < 2 or j + 1 >= n:
            continue
        R = h[j - 1] - l[j - 1]
        if R <= 0:
            continue
        a = day_start_i1(c, j); z = day_start_i1(c, j + 1)
        up, dn = o[j] + 0.5 * R, o[j] - 0.5 * R
        fu = first_cross(c, a, z, up, 1); fd = first_cross(c, a, z, dn, -1)
        cands = [(f, s, lv) for f, s, lv in ((fu, 1, up), (fd, -1, dn)) if f is not None]
        if not cands:
            continue
        fi, s, lv = min(cands)
        if fi + 1 >= z:
            continue
        e = lv + (c.sp[fi] if s > 0 else 0)
        ex = None
        for q in range(j + 1, min(j + 21, n)):
            if (o[q] - e) * s > 0:
                ex = q; break
        ex = ex if ex is not None else min(j + 21, n - 1)
        rows.append(dict(act=fi + 1, side=s, sl=lv - s * R, expiry=fi + 1, texit=day_start_i1(c, ex)))
    return rows


# 17. Larry Williams Oops! (RTH gap beyond prior RTH extreme, fade back through it, exit at the close)
def lw_oops(c: Ctx):
    b = c.b5; rows = []; prev = None
    for D in c.days(b):
        a, z = c.rng_idx(b, D, hm(9, 30), hm(16))
        if z - a < 60:
            prev = None; continue
        ph, pl = (prev or (None, None))
        prev = (b["h"][a:z].max(), b["l"][a:z].min())
        if ph is None:
            continue
        op = b["o"][a]
        s = 1 if op < pl else (-1 if op > ph else 0)
        if s == 0:
            continue
        lvl = pl if s > 0 else ph
        i0 = c.i1(c.T(D, hm(9, 30))); i1 = c.i1(c.T(D, hm(16)))
        fi = first_cross(c, i0, i1, lvl, s)
        if fi is None or fi + 1 >= i1:
            continue
        ext = c.m1["l"][i0:fi + 1].min() if s > 0 else c.m1["h"][i0:fi + 1].max()
        rows.append(dict(act=fi + 1, side=s, sl=ext, expiry=fi + 1, texit=i1))
    return rows


# 18. Larry Connors RSI(2)
def connors_rsi2(c: Ctx):
    d = c.d1; cl, h, l = d["c"], d["h"], d["l"]; n = len(cl)
    r2 = rsi(cl, 2); s200 = sma(cl, 200); s5 = sma(cl, 5); A = atr(h, l, cl, 10); rows = []
    j = 201; vd = set(valid_days(c))
    while j < n - 1:
        s = 0
        if j in vd and cl[j] > s200[j] and r2[j] < 10:
            s = 1
        elif j in vd and cl[j] < s200[j] and r2[j] > 90:
            s = -1
        if s == 0:
            j += 1; continue
        ex = None
        for q in range(j + 1, n):
            if (cl[q] - s5[q]) * s > 0:
                ex = q; break
        ex = ex if ex is not None else n - 2
        a = day_start_i1(c, j + 1)
        e = cl[j]
        rows.append(dict(act=a, side=s, sl=e - s * 3 * A[j], expiry=a, texit=day_start_i1(c, ex + 1)))
        j = ex + 1
    return rows


# 19. Rayner Teo 200/50 MA pullback
def rayner_ma_pullback(c: Ctx):
    d = c.d1; o, h, l, cl = d["o"], d["h"], d["l"], d["c"]; n = len(cl)
    s200, s50 = sma(cl, 200), sma(cl, 50); A = atr(h, l, cl, 14); rows = []
    for j in valid_days(c):
        if j < 201 or j + 1 >= n:
            continue
        s = 0
        if cl[j] > s200[j] and l[j] <= s50[j] < cl[j] and cl[j] > o[j]:
            s = 1
        elif cl[j] < s200[j] and h[j] >= s50[j] > cl[j] and cl[j] < o[j]:
            s = -1
        if s == 0:
            continue
        stop = (l[j - 4:j + 1].min() - A[j]) if s > 0 else (h[j - 4:j + 1].max() + A[j])
        tgt = h[j - 20:j + 1].max() if s > 0 else l[j - 20:j + 1].min()
        if (tgt - cl[j]) * s <= 0:
            continue
        a = day_start_i1(c, j + 1)
        rows.append(dict(act=a, side=s, sl=stop, tp=tgt, expiry=a, texit=day_start_i1(c, min(j + 31, n - 1))))
    return rows


# 20. Ali Khan dealing range (1H): raid + closure -> 75% premium/discount entry, stop 100%, target 0% (=3R)
def ali_khan_drt(c: Ctx):
    b = c.h1; h, l, cl = b["h"], b["l"], b["c"]; n = len(cl)
    sh, sl_, lsh, lsl, ish, isl = c.swing_arrays(b, 2, "h1k2")
    bd = structure_bias(c.d1, 2)
    jd = np.searchsorted(c.d1["t"] + 86400, b["t"] + 3600, "right") - 1
    BD = np.where(jd >= 0, bd[np.clip(jd, 0, None)], 0)
    rows = []; k = 30
    while k < n - 2:
        s = 0
        if BD[k] < 0 and h[k] > lsh[k - 1]:
            s = -1; lvl_close = lsl[k - 1]
        elif BD[k] > 0 and l[k] < lsl[k - 1]:
            s = 1; lvl_close = lsh[k - 1]
        if s == 0:
            k += 1; continue
        hit = None
        for q in range(k + 1, min(k + 25, n - 1)):
            if (s < 0 and cl[q] < lvl_close) or (s > 0 and cl[q] > lvl_close):
                hit = q; break
        if hit is None:
            k += 1; continue
        if s < 0:
            top = h[k:hit + 1].max(); bot = l[k:hit + 1].min()
            ent = bot + 0.75 * (top - bot); stop, tp = top, bot
        else:
            bot = l[k:hit + 1].min(); top = h[k:hit + 1].max()
            ent = top - 0.75 * (top - bot); stop, tp = bot, top
        rows.append(dict(act=b["nxt"][hit], side=s, otype=1, price=ent, sl=stop, tp=tp,
                         expiry=b["nxt"][min(hit + 48, n - 1)], texit=b["nxt"][min(hit + 48 + 72, n - 1)]))
        k += 1
    return dedupe(rows)


STRATEGIES = {
    "ICT Silver Bullet": (ict_silver_bullet, ["NAS100", "US500", "EURUSD", "GBPUSD"]),
    "ICT 2022 Model": (ict_2022, ["NAS100", "US500", "EURUSD", "GBPUSD"]),
    "ICT Judas Swing": (ict_judas, ["EURUSD", "GBPUSD", "NAS100", "US500"]),
    "TJR sweep-BOS-FVG": (tjr, ["NAS100", "US500"]),
    "Powell 10AM model": (powell_10am, ["NAS100"]),
    "Aziz 5m ORB": (aziz_orb, ["NAS100", "US500"]),
    "JDun 15m ORB retest": (jdun_orb, ["NAS100"]),
    "Umar ORB + VWAP": (umar_orb_vwap, ["NAS100", "US500"]),
    "Casper SMC OB": (casper_smc, ["EURUSD", "GBPUSD", "XAUUSD", "NAS100"]),
    "Mentfx ICI": (mentfx_ici, ["EURUSD", "GBPUSD", "XAUUSD", "NAS100"]),
    "Waqar Asim scalp": (waqar, ["EURUSD", "GBPUSD"]),
    "Tori trendline break": (tori_trendline, ["EURUSD", "GBPUSD", "XAUUSD", "NAS100", "US500"]),
    "Qullamaggie breakout": (qullamaggie, ["NAS100", "BTCUSD"]),
    "Raschke Turtle Soup": (turtle_soup, ["US500", "NAS100", "XAUUSD", "EURUSD", "GBPUSD", "USDJPY"]),
    "Raschke Holy Grail": (holy_grail, ["US500", "NAS100", "XAUUSD", "EURUSD", "GBPUSD", "USDJPY"]),
    "L. Williams vol breakout": (lw_vol_breakout, ["US500", "NAS100"]),
    "L. Williams Oops": (lw_oops, ["US500", "NAS100"]),
    "Connors RSI(2)": (connors_rsi2, ["US500", "NAS100"]),
    "Rayner Teo MA pullback": (rayner_ma_pullback, ["EURUSD", "GBPUSD", "USDJPY", "XAUUSD", "NAS100", "US500", "BTCUSD"]),
    "Ali Khan DRT": (ali_khan_drt, ["NAS100", "US500", "EURUSD", "GBPUSD"]),
}
