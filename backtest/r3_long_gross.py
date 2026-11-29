"""Gross (zero-spread) check of candidate A, 2015-2024. The flat spread in price units costs
more in old years when prices were lower, so this shows whether any edge existed before costs."""
import os
from dataclasses import replace
import pandas as pd
from sweeprb import ASIA, NY, run, to_df
from diagnostics import PN, OUT
from r3_long_check import P
from r3_sweep_continuation import continuation_signal
rows = []
for sym in ["XAUUSD_LONG", "NAS100_LONG", "EURUSD_LONG", "BTCUSD_LONG"]:
    for preset in (ASIA, NY):
        for sig in ("sweep", "close"):
            tr, _ = run(sym, replace(P(sym, preset), spread_mult=0.0), end=int(pd.Timestamp("2025-01-01").timestamp()),
                        gen=continuation_signal, gen_kw=dict(sig=sig, katr=1.5))
            df = to_df(tr)
            rows.append(dict(symbol=sym[:-5], preset=PN[preset], signal=sig, trades=len(df), gross_avg_r=df.r.mean(),
                             gross_2015_2020=df.r[df.signal_time.dt.year <= 2020].mean(),
                             gross_2021_2024=df.r[df.signal_time.dt.year >= 2021].mean()))
            print(rows[-1], flush=True)
pd.DataFrame(rows).to_csv(os.path.join(OUT, "r3_long_gross.csv"), index=False)
