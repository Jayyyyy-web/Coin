"""Round 3: out-of-sample check of candidate A on years the grid never saw.
Fixed, pre-specified settings (middle of the 2025-26 grid, NOT the best cell): k_atr = 1.5, RR = 2.
XAUUSD / NAS100 / EURUSD: HistData 2015-2026. BTCUSD: Binance 2021-2026.
Also: long/short split and a random-direction control (same timing, same ATR stop) with N seeds."""
import os
from dataclasses import replace
from multiprocessing import Pool

import numpy as np
import pandas as pd

from sweeprb import ASIA, NY, Params, run, metrics, to_df
from diagnostics import ASIA_SPREAD_MULT, rstats, PN, OUT
from r3_sweep_continuation import continuation_signal

SYMS = ["XAUUSD_LONG", "NAS100_LONG", "EURUSD_LONG", "BTCUSD_LONG"]
N_CTRL = int(os.environ.get("SRB_NCTRL", 100))
CTRL_CELLS = [("XAUUSD_LONG", NY), ("NAS100_LONG", NY), ("NAS100_LONG", ASIA), ("BTCUSD_LONG", NY)]


def P(sym, preset):
    base = sym.replace("_LONG", "")
    return Params(preset=preset, break_even=False, rr=2.0,
                  spread_mult=ASIA_SPREAD_MULT[base] if preset == ASIA else 1.0)


def _ctrl(a):
    sym, preset, seed = a
    tr, _ = run(sym, P(sym, preset), gen=continuation_signal, gen_kw=dict(sig="sweep", katr=1.5, rand=True), seed=seed)
    return sym, preset, seed, metrics(tr)["avg_r"]


def main():
    rows, yearly = [], []
    for sym in SYMS:
        for preset in (ASIA, NY):
            for sig in ("sweep", "close"):
                tr, _ = run(sym, P(sym, preset), gen=continuation_signal, gen_kw=dict(sig=sig, katr=1.5))
                df = to_df(tr); m = metrics(tr)
                y = df.signal_time.dt.year
                per = {"2015-2020": df[y <= 2020], "2021-2024": df[(y >= 2021) & (y <= 2024)], "2025-2026": df[y >= 2025]}
                row = dict(symbol=sym.replace("_LONG", ""), preset=PN[preset], signal=sig, trades=m["trades"],
                           avg_r=m["avg_r"], pf=m["pf"], max_dd=m["max_dd_pct"], net_pct=m["net_pct"],
                           long_r=df.r[df.side > 0].mean(), short_r=df.r[df.side < 0].mean(),
                           pos_years=int((df.groupby(y).r.mean() > 0).sum()), years=int(y.nunique()))
                for k, v in per.items():
                    s = rstats(v.r)
                    row[f"{k}_n"] = s["n"]; row[f"{k}_r"] = s["avg_r"]
                rows.append(row)
                for yy, g in df.groupby(y):
                    yearly.append(dict(symbol=row["symbol"], preset=row["preset"], signal=sig, year=yy, trades=len(g),
                                       avg_r=g.r.mean(), sum_r=g.r.sum()))
                print(row, flush=True)
    pd.DataFrame(rows).to_csv(os.path.join(OUT, "r3_long_check.csv"), index=False)
    pd.DataFrame(yearly).to_csv(os.path.join(OUT, "r3_long_check_yearly.csv"), index=False)
    jobs = [(s, p, k) for s, p in CTRL_CELLS for k in range(1, N_CTRL + 1)]
    with Pool(int(os.environ.get("SRB_PROCS", 6))) as pool:
        C = pd.DataFrame(pool.map(_ctrl, jobs, chunksize=4), columns=["sym", "preset", "seed", "avg_r"])
    C.to_csv(os.path.join(OUT, "r3_long_random_control.csv"), index=False)
    print("done")


if __name__ == "__main__":
    main()
