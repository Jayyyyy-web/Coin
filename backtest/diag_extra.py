"""Extra checks after diagnostics.py: (1) random benchmark with MARKET entry (fair comparison for the
market-entry / opposite variants), (2) first-half vs second-half split for every cell that came out >= 0R."""
import os
from multiprocessing import Pool

import numpy as np
import pandas as pd

from sweeprb import ASIA, NY, run, metrics, to_df, random_signal, cascade_signal
from diagnostics import params, rstats, wick_round, SYMBOLS, PN, ROUND, N_RANDOM, OUT
from data import load


def _job(a):
    sym, preset, q, seed = a
    tr, _ = run(sym, params(sym, preset), gen=random_signal, gen_kw=dict(q=q, market=True), seed=seed)
    m = metrics(tr)
    return sym, preset, seed, m["trades"], m["avg_r"]


def halves(df, sym):
    t = load(sym).t
    mid = pd.to_datetime(int(t.iloc[0] + (t.iloc[-1] - t.iloc[0]) / 2), unit="s")
    a = rstats(df.r[df.signal_time < mid]); b = rstats(df.r[df.signal_time >= mid])
    return a, b


def main():
    L = ["", "## d) Extra checks", "",
         f"### Random benchmark with MARKET entry at the next open ({N_RANDOM} runs; SL beyond the random bar, TP 2R)", "",
         "| Config | Market-entry SweepRB avg R | Opposite avg R | Random-market p5 | median | p95 | % random ≥ market-entry SweepRB | % random ≥ opposite |",
         "|---|---|---|---|---|---|---|---|"]
    jobs, ref = [], {}
    for sym in SYMBOLS:
        for preset in (ASIA, NY):
            p = params(sym, preset)
            tr, st = run(sym, p, gen_kw=dict(mode="market"))
            to, _ = run(sym, p, gen_kw=dict(mode="opposite"))
            ref[(sym, preset)] = (metrics(tr)["avg_r"], metrics(to)["avg_r"], to_df(tr), to_df(to))
            q = st["placed"] / max(st["evals"], 1)
            jobs += [(sym, preset, q, s) for s in range(1001, 1001 + N_RANDOM)]
    with Pool(int(os.environ.get("SRB_PROCS", 6))) as pool:
        res = pd.DataFrame(pool.map(_job, jobs, chunksize=10), columns=["sym", "preset", "seed", "trades", "avg_r"])
    res.to_csv(os.path.join(OUT, "diag_random_market_mc.csv"), index=False)
    for sym in SYMBOLS:
        for preset in (ASIA, NY):
            rs = res[(res.sym == sym) & (res.preset == preset)].avg_r.dropna()
            mk, op = ref[(sym, preset)][:2]
            pc = np.percentile(rs, [5, 50, 95])
            L.append(f"| {sym} {PN[preset]} | {mk:+.2f} | {op:+.2f} | {pc[0]:+.2f} | {pc[1]:+.2f} | {pc[2]:+.2f} | "
                     f"{(rs >= mk).mean()*100:.0f}% | {(rs >= op).mean()*100:.0f}% |")

    # half splits for the cells that were >= 0R
    L += ["", "### Half-period split for every cell that came out at or above 0R", "",
          "| Cell | Trades | Avg R | H1 trades | H1 avg R | H2 trades | H2 avg R |", "|---|---|---|---|---|---|---|"]
    cells = []
    for sym in SYMBOLS:
        for preset in (ASIA, NY):
            p = params(sym, preset)
            mk_df, op_df = ref[(sym, preset)][2], ref[(sym, preset)][3]
            cells.append((f"{sym} {PN[preset]} opposite direction", op_df))
            cells.append((f"{sym} {PN[preset]} market-entry SweepRB", mk_df))
            ctr, _ = run(sym, p, gen=cascade_signal, gen_kw=dict(step=ROUND[sym][0], mode="continue"))
            cells.append((f"{sym} {PN[preset]} cascade continuation", to_df(ctr)))
            btr, _ = run(sym, p)
            bdf = to_df(btr)
            for step in ROUND[sym]:
                flag = np.array([wick_round(t, step) for t in btr])
                cells.append((f"{sym} {PN[preset]} SweepRB wick reaches round {step:g}", bdf[flag]))
    for name, df in cells:
        if len(df) == 0 or df.r.mean() < 0:
            continue
        a, b = halves(df, name.split()[0])
        L.append(f"| {name} | {len(df)} | {df.r.mean():+.2f} | {a['n']} | {a['avg_r']:+.2f} | {b['n']} | {b['avg_r']:+.2f} |")
    with open(os.path.join(OUT, "DIAGNOSTICS.md"), "a") as f:
        f.write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
