"""Run every strategy on one symbol: trades, split stats, matched random benchmark. Usage: run_symbol.py SYM"""
import os, sys, time, json
import numpy as np, pandas as pd
import common as C, strategies as S

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "results", "traders")
os.makedirs(OUT, exist_ok=True)
REPS = int(os.environ.get("REPS", 200))


def split_masks(t):
    y = C.year_of(t)
    return {"all": np.ones(len(t), bool), "2015-20": y <= 2020, "2021-26": y >= 2021, "2025-26": y >= 2025}


def main(sym):
    m1 = C.load_m1(sym); sp = C.spread_arr(sym, m1["c"])
    ctx = S.Ctx(sym, m1, sp)
    rows_out = []; trades_all = []
    for name, (fn, native) in S.STRATEGIES.items():
        t0 = time.time()
        od = C.make_orders(fn(ctx))
        res = C.run_orders(m1, sp, od)
        rec = {"strategy": name, "symbol": sym, "native": sym in native, "signals": len(od["act"])}
        if len(res):
            masks = split_masks(res.t.values)
            for k, msk in masks.items():
                st = C.stats(res.R.values[msk])
                for kk, v in st.items():
                    rec[f"{k}_{kk}"] = v
            rnd = C.random_benchmark(m1, sp, res, reps=REPS, seed=abs(hash((name, sym))) % 2**31)
            for i, k in enumerate(["all", "2015-20", "2021-26", "2025-26"]):
                col = rnd[:, i]; col = col[np.isfinite(col)]
                real = rec.get(f"{k}_avgR", np.nan)
                rec[f"{k}_rand_avgR"] = col.mean() if len(col) else np.nan
                rec[f"{k}_p_vs_rand"] = (np.sum(col >= real) + 1) / (len(col) + 1) if len(col) and np.isfinite(real) else np.nan
            rnd2 = C.random_benchmark(m1, sp, res, reps=REPS, seed=abs(hash((name, sym, 2))) % 2**31, keep_side=True)
            for i, k in enumerate(["all", "2015-20", "2021-26", "2025-26"]):
                col = rnd2[:, i]; col = col[np.isfinite(col)]
                real = rec.get(f"{k}_avgR", np.nan)
                rec[f"{k}_randside_avgR"] = col.mean() if len(col) else np.nan
                rec[f"{k}_p_vs_randside"] = (np.sum(col >= real) + 1) / (len(col) + 1) if len(col) and np.isfinite(real) else np.nan
            r = res.copy(); r["strategy"] = name; r["symbol"] = sym
            trades_all.append(r)
        rows_out.append(rec)
        print(f"{sym:7s} {name:26s} sig={rec['signals']:5d} trades={rec.get('all_trades', 0):5} "
              f"avgR={rec.get('all_avgR', np.nan):+.3f} p={rec.get('all_p_vs_rand', np.nan):.3f} {time.time()-t0:.1f}s", flush=True)
    pd.DataFrame(rows_out).to_csv(os.path.join(OUT, f"summary_{sym}.csv"), index=False)
    if trades_all:
        pd.concat(trades_all).to_csv(os.path.join(OUT, f"trades_{sym}.csv.gz"), index=False)


if __name__ == "__main__":
    main(sys.argv[1])
