"""Look-ahead audit: rebuild every strategy on data truncated at a cut date and check that all orders
activated before the cut are identical to the full-data run."""
import sys
import numpy as np, pandas as pd
import common as C, strategies as S

sym = sys.argv[1]; cuts = sys.argv[2:] or ["2019-06-12", "2023-11-08"]
m1 = C.load_m1(sym); sp = C.spread_arr(sym, m1["c"])
full = S.Ctx(sym, m1, sp)
for name, (fn, _) in S.STRATEGIES.items():
    of = pd.DataFrame(fn(full))
    bad = 0; tot = 0
    for cut in cuts:
        T = pd.Timestamp(cut).value // 10**9
        n = int(np.searchsorted(m1["t"], T))
        mt = {k: v[:n] for k, v in m1.items()}
        ot = pd.DataFrame(fn(S.Ctx(sym, mt, sp[:n])))
        guard = n - 3 * 1440 * 3          # ignore orders whose lifetime crosses the cut
        a = of[(of.act < guard)].copy() if len(of) else of
        b = ot[(ot.act < guard)].copy() if len(ot) else ot
        cols = ["act", "side", "price", "sl", "tp"] if "price" in of else ["act", "side", "sl"]
        cols = [c for c in cols if c in a.columns]
        a = a[cols].round(8).fillna(-1).reset_index(drop=True); b = b[cols].round(8).fillna(-1).reset_index(drop=True)
        tot += len(a)
        if len(a) != len(b) or not (a.values == b.values).all():
            m = pd.concat([a.assign(src="full"), b.assign(src="trunc")]).drop_duplicates(cols, keep=False)
            bad += len(m)
    print(f"{name:26s} orders_checked={tot:6d} mismatches={bad}", flush=True)
