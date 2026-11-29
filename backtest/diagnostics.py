"""SweepRB diagnostics (break-even OFF, all 4 symbols, both presets).

a) Round-number split (Osler 2003): reversal case = sweep wick reaches a round number beyond the swept
   range level and the bar closes back inside; stop-cascade case = bar closes beyond a round number that
   lies beyond the range level (traded as continuation and as a fade).
b) Relative-volume split: pre-window hour range (no look-ahead) and first window hour range (look-ahead,
   diagnostic only) vs the 14-session average; BTC also uses real volume.
c) Benchmarks with the same hours and SL/TP geometry: random entries (Monte Carlo), opposite direction,
   same signal with market entry, plain Turtle Soup (failed 20-bar breakout).

Asia preset runs use the STRICT cost check (wider Asian-session spreads), see ASIA_SPREAD_MULT.
"""
import os
from dataclasses import replace
from multiprocessing import Pool

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from sweeprb import (ASIA, NY, Params, SPECS, run, metrics, to_df, sweep_signal, random_signal,
                     turtle_soup_signal, cascade_signal, round_levels_between, bars_for, preset_minutes)
from data import load

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")
PNG_DIR = os.environ.get("SRB_PNG_DIR", OUT)
os.makedirs(OUT, exist_ok=True)
SYMBOLS = ["EURUSD", "XAUUSD", "NAS100", "BTCUSD"]
PN = {ASIA: "Asia", NY: "NY"}
ASIA_SPREAD_MULT = {"EURUSD": 1.5, "XAUUSD": 2.5, "NAS100": 2.0, "BTCUSD": 1.0}
ROUND = {"EURUSD": (0.0050, 0.0100), "XAUUSD": (10.0, 50.0), "NAS100": (50.0, 100.0), "BTCUSD": (500.0, 1000.0)}
N_RANDOM = int(os.environ.get("SRB_NRANDOM", 200))


def params(sym, preset):
    return Params(preset=preset, break_even=False,
                  spread_mult=ASIA_SPREAD_MULT[sym] if preset == ASIA else 1.0)


def rstats(r):
    r = np.asarray(r, float)
    if len(r) == 0:
        return dict(n=0, win=np.nan, avg_r=np.nan, pf=np.nan, sum_r=0.0)
    gp, gl = r[r > 0].sum(), -r[r < 0].sum()
    return dict(n=len(r), win=(r > 0).mean() * 100, avg_r=r.mean(), pf=gp / gl if gl > 0 else np.inf, sum_r=r.sum())


def wick_round(tr, step):
    m = tr.meta
    if tr.side < 0:
        return len(round_levels_between(m["rh"], m["rb_h"], step)) > 0
    return len(round_levels_between(-m["rl"], -m["rb_l"], step)) > 0


def session_ratios(sym, preset):
    """Per session start (es): pre-window-hour range ratio, first-window-hour range ratio, BTC volume ratio."""
    m1 = load(sym)
    t = m1.t.values; h = m1.h.values; l = m1.l.values
    v = m1.v.values if "v" in m1 else None
    gRS, gRE, gES, gEE = preset_minutes(Params(preset=preset))
    days = np.arange(t[0] - t[0] % 86400, t[-1] + 86400, 86400)
    rows = []
    for d in days:
        es = d + gES * 60
        out = dict(es=es)
        for name, a, b in (("pre", es - 3600, es), ("first", es, es + 3600)):
            i, j = np.searchsorted(t, a), np.searchsorted(t, b)
            if j - i >= 20:
                out[name] = h[i:j].max() - l[i:j].min()
                if v is not None:
                    out[name + "_vol"] = v[i:j].sum()
        rows.append(out)
    df = pd.DataFrame(rows).set_index("es")
    for c in [c for c in df.columns]:
        base = df[c].shift(1).rolling(14, min_periods=10).mean()     # only previous sessions
        df[c + "_ratio"] = df[c] / base
    return df


def bucket(x):
    if not np.isfinite(x):
        return "n/a"
    return "low (<0.8x)" if x < 0.8 else ("high (>1.25x)" if x > 1.25 else "normal")


def _rand_job(args):
    sym, preset, q, seed = args
    tr, st = run(sym, params(sym, preset), gen=random_signal, gen_kw=dict(q=q), seed=seed)
    m = metrics(tr)
    return sym, preset, seed, m["trades"], m["avg_r"], m["pf"], m["net_pct"]


def main():
    lines = ["# SweepRB diagnostics (break-even off)", "",
             "All runs: EA defaults except break-even OFF. Asia preset uses STRICT costs: spread × "
             + ", ".join(f"{s} {m}×" for s, m in ASIA_SPREAD_MULT.items())
             + " (gold Asian spreads are 2–3× wider). NY preset uses the normal costs. R = P&L / risk money.", ""]
    base_rows, round_rows, casc_rows, vol_rows, bench_rows = [], [], [], [], []
    rand_jobs = []
    base_r = {}
    for sym in SYMBOLS:
        for preset in (ASIA, NY):
            p = params(sym, preset)
            tr, st = run(sym, p)
            df = to_df(tr)
            m = metrics(tr)
            base_r[(sym, preset)] = m["avg_r"]
            avg_risk = np.mean([abs(t.fill - t.sl0) for t in tr])
            sp = SPECS[sym].spread * p.spread_mult
            base_rows.append(dict(config=f"{sym} {PN[preset]}", **rstats(df.r), net_pct=m["net_pct"],
                                  max_dd=m["max_dd_pct"], avg_risk=avg_risk, spread_in_R=sp / avg_risk))
            # a) round numbers
            for step in ROUND[sym]:
                flag = np.array([wick_round(t, step) for t in tr])
                r = df.r.values
                round_rows.append(dict(config=f"{sym} {PN[preset]}", step=step, group="wick reaches round no.",
                                       **rstats(r[flag])))
                round_rows.append(dict(config=f"{sym} {PN[preset]}", step=step, group="no round no. in wick",
                                       **rstats(r[~flag])))
            for mode in ("continue", "fade"):
                ctr, _ = run(sym, p, gen=cascade_signal, gen_kw=dict(step=ROUND[sym][0], mode=mode))
                cm = metrics(ctr); cdf = to_df(ctr)
                casc_rows.append(dict(config=f"{sym} {PN[preset]}", mode=mode, step=ROUND[sym][0],
                                      **rstats(cdf.r if len(cdf) else []), net_pct=cm["net_pct"]))
            # b) relative volume
            sr = session_ratios(sym, preset)
            es = np.array([t.meta["es"] for t in tr])
            for col in [c for c in sr.columns if c.endswith("_ratio")]:
                x = sr[col].reindex(es).values
                b = np.array([bucket(v) for v in x])
                for g in ("low (<0.8x)", "normal", "high (>1.25x)"):
                    vol_rows.append(dict(config=f"{sym} {PN[preset]}", metric=col, bucket=g,
                                         **rstats(df.r.values[b == g])))
            # c) benchmarks
            for name, kw in (("Opposite direction (market, same risk)", dict(gen_kw=dict(mode="opposite"))),
                             ("Same signal, market entry", dict(gen_kw=dict(mode="market"))),
                             ("Turtle Soup 20-bar (market)", dict(gen=turtle_soup_signal))):
                btr, _ = run(sym, p, **kw)
                bm = metrics(btr); bdf = to_df(btr)
                bench_rows.append(dict(config=f"{sym} {PN[preset]}", bench=name, **rstats(bdf.r if len(bdf) else []),
                                       net_pct=bm["net_pct"]))
            q = st["placed"] / max(st["evals"], 1)
            rand_jobs += [(sym, preset, q, s) for s in range(1, N_RANDOM + 1)]
            print(sym, PN[preset], "done", flush=True)

    with Pool(int(os.environ.get("SRB_PROCS", 6))) as pool:
        rr = pool.map(_rand_job, rand_jobs, chunksize=10)
    rand = pd.DataFrame(rr, columns=["sym", "preset", "seed", "trades", "avg_r", "pf", "net_pct"])
    rand.to_csv(os.path.join(OUT, "diag_random_mc.csv"), index=False)

    B = pd.DataFrame(base_rows); R = pd.DataFrame(round_rows); C = pd.DataFrame(casc_rows)
    V = pd.DataFrame(vol_rows); BM = pd.DataFrame(bench_rows)
    for n, d in (("base", B), ("round", R), ("cascade", C), ("relvol", V), ("bench", BM)):
        d.to_csv(os.path.join(OUT, f"diag_{n}.csv"), index=False)

    f2 = lambda x: "inf" if x == np.inf else ("–" if pd.isna(x) else f"{x:.2f}")
    f2s = lambda x: "–" if pd.isna(x) else f"{x:+.2f}"
    lines += ["## Baseline (BE off)", "", "| Config | Trades | Win | Avg R | PF | Net | Max DD | Avg stop | Spread as % of 1R |",
              "|---|---|---|---|---|---|---|---|---|"]
    for _, x in B.iterrows():
        lines.append(f"| {x.config} | {x.n} | {x.win:.1f}% | {f2s(x.avg_r)} | {f2(x.pf)} | {x.net_pct:+.1f}% | "
                     f"{x.max_dd:.1f}% | {x.avg_risk:.5g} | {x.spread_in_R*100:.0f}% |")
    lines += ["", "## a) Round-number split of SweepRB trades", "",
              "| Config | Round step | Group | Trades | Win | Avg R | PF |", "|---|---|---|---|---|---|---|"]
    for _, x in R.iterrows():
        lines.append(f"| {x.config} | {x.step:g} | {x.group} | {x.n} | {x.win:.1f}% | {f2s(x.avg_r)} | {f2(x.pf)} |")
    lines += ["", "### Stop-cascade bars (close beyond a round number beyond the range level), market entry, TP 2R", "",
              "| Config | Traded as | Trades | Win | Avg R | PF | Net |", "|---|---|---|---|---|---|---|"]
    for _, x in C.iterrows():
        lines.append(f"| {x.config} | {x['mode']} | {x.n} | {x.win:.1f}% | {f2s(x.avg_r)} | {f2(x.pf)} | {x.net_pct:+.1f}% |")
    lines += ["", "## b) Relative-volume split", "",
              "`pre_ratio` = range of the hour before the entry window ÷ 14-session average (no look-ahead). "
              "`first_ratio` = range of the first hour of the entry window (look-ahead for trades taken in that hour, diagnostic only). "
              "`*_vol_ratio` = Binance volume (BTC only; HistData has no volume).", "",
              "| Config | Metric | Bucket | Trades | Win | Avg R | PF |", "|---|---|---|---|---|---|---|"]
    for _, x in V.iterrows():
        lines.append(f"| {x.config} | {x.metric} | {x.bucket} | {x.n} | {f2(x.win)}{'%' if x.n else ''} | {f2s(x.avg_r)} | {f2(x.pf)} |")
    lines += ["", f"## c) Benchmarks (same hours, same SL/TP geometry), random = {N_RANDOM} Monte Carlo runs", "",
              "| Config | SweepRB avg R | Random p5 | p25 | median | p75 | p95 | % random runs ≥ SweepRB | Opposite | Market-entry SweepRB | Turtle Soup |",
              "|---|---|---|---|---|---|---|---|---|---|---|"]
    for sym in SYMBOLS:
        for preset in (ASIA, NY):
            cfg = f"{sym} {PN[preset]}"
            rs = rand[(rand.sym == sym) & (rand.preset == preset)].avg_r.dropna()
            sb = base_r[(sym, preset)]
            pc = np.percentile(rs, [5, 25, 50, 75, 95])
            bb = BM[BM.config == cfg].set_index("bench")
            g = lambda n: f"{bb.loc[n, 'avg_r']:+.2f} ({int(bb.loc[n, 'n'])})"
            lines.append(f"| {cfg} | {sb:+.2f} | " + " | ".join(f"{v:+.2f}" for v in pc)
                         + f" | {(rs >= sb).mean()*100:.0f}% | {g('Opposite direction (market, same risk)')} | "
                           f"{g('Same signal, market entry')} | {g('Turtle Soup 20-bar (market)')} |")
    lines += ["", "Benchmark cells show avg R (trades). Full numbers in `diag_*.csv`."]
    open(os.path.join(OUT, "DIAGNOSTICS.md"), "w").write("\n".join(lines) + "\n")

    # plot: random distributions vs SweepRB
    fig, axes = plt.subplots(2, 4, figsize=(16, 7))
    for ax, (sym, preset) in zip(axes.T.flat, [(s, p) for s in SYMBOLS for p in (ASIA, NY)]):
        rs = rand[(rand.sym == sym) & (rand.preset == preset)].avg_r.dropna()
        ax.hist(rs, bins=30, color="#9bb", edgecolor="white")
        ax.axvline(base_r[(sym, preset)], color="crimson", lw=2, label="SweepRB")
        ax.axvline(0, color="k", lw=0.8, ls="--")
        ax.set_title(f"{sym} {PN[preset]}: avg R, {len(rs)} random runs", fontsize=9); ax.legend(fontsize=8)
    fig.tight_layout(); fig.savefig(os.path.join(PNG_DIR, "diag_random_vs_sweeprb.png"), dpi=110)
    fig.savefig(os.path.join(OUT, "diag_random_vs_sweeprb.svg")); plt.close(fig)
    print("done")


if __name__ == "__main__":
    main()
