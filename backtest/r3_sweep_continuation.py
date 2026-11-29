"""Round 3, candidate A: sweep CONTINUATION with an ATR stop (same engine, fills, costs as rounds 1-2).

Signals (session range + entry windows of the EA's presets, max 2 trades/session, BE off,
Asia preset at the strict cost multipliers from diagnostics.py):
  sweep : the EA's sweep bar (wick beyond the range level, close back inside, wick >= 40%), no 15m filter,
          traded in the direction of the BREAK (buy after a high sweep, sell after a low sweep)
  close : first 5m bar that CLOSES beyond the range level (previous bar closed inside) -> trade with it
Entry at market on the next bar open. Stop = k x ATR(14) of closed 15m bars, TP = RR x stop.
Grid: 2 signals x k in {1, 1.5, 2} x RR in {1.5, 2, 3} = 18 variants per symbol/preset, 144 total.
"""
import os
from dataclasses import replace

import numpy as np
import pandas as pd

from sweeprb import ASIA, NY, run, metrics, to_df
from diagnostics import params, rstats, SYMBOLS, PN, OUT
from diag_extra import halves


def atr15(c):
    m15, now = c["m15"], c["t"]
    end = np.searchsorted(m15.t, now - now % 900, "left")
    if end < 16:
        return None
    H, L, C = m15.h[end - 15:end], m15.l[end - 15:end], m15.c[end - 15:end]
    tr = np.maximum(H[1:], C[:-1]) - np.minimum(L[1:], C[:-1])
    return tr.mean()


def continuation_signal(c):
    k, m5, p, sp = c["k"], c["m5"], c["p"], c["sp"]
    rs, re, es, ee = c["sess"]
    rhl = m5.range_hl(rs, re, 3)
    if rhl is None or k < 1:
        return None
    rh, rl = rhl
    o, h, l, cl = m5.o[k], m5.h[k], m5.l[k], m5.c[k]
    side = 0
    if c["sig"] == "sweep":
        rng = h - l
        if rng <= 0:
            return None
        if h > rh and cl < rh and (h - max(o, cl)) / rng * 100 >= p.min_wick_pct:
            side = 1
        elif l < rl and cl > rl and (min(o, cl) - l) / rng * 100 >= p.min_wick_pct:
            side = -1
    else:
        pc = m5.c[k - 1]
        if cl > rh and pc <= rh:
            side = 1
        elif cl < rl and pc >= rl:
            side = -1
    if side == 0:
        return None
    if c.get("rand"):                       # control: same timing and stop, random direction
        side = 1 if c["rng"].random() < 0.5 else -1
    a = atr15(c)
    if a is None or a <= 0:
        return None
    d = c["katr"] * a + (sp if side < 0 else 0.0)
    return dict(side=side, entry=None, sl=None, sl_dist=d)


def main():
    rows = []
    for sym in SYMBOLS:
        for preset in (ASIA, NY):
            for sig in ("sweep", "close"):
                for katr in (1.0, 1.5, 2.0):
                    for rr in (1.5, 2.0, 3.0):
                        p = replace(params(sym, preset), rr=rr)
                        tr, st = run(sym, p, gen=continuation_signal, gen_kw=dict(sig=sig, katr=katr))
                        df = to_df(tr); m = metrics(tr)
                        a, b = halves(df, sym) if len(df) else (rstats([]), rstats([]))
                        rows.append(dict(symbol=sym, preset=PN[preset], signal=sig, k_atr=katr, rr=rr,
                                         trades=m["trades"], win=m["win_rate"], avg_r=m["avg_r"], pf=m["pf"],
                                         max_dd=m["max_dd_pct"], net_pct=m["net_pct"],
                                         h1_n=a["n"], h1_r=a["avg_r"], h2_n=b["n"], h2_r=b["avg_r"]))
                        print(rows[-1], flush=True)
    R = pd.DataFrame(rows)
    R.to_csv(os.path.join(OUT, "r3_sweep_continuation.csv"), index=False)


if __name__ == "__main__":
    main()
