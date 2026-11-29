"""Run every configuration, write results/ (CSV, Markdown, equity curves)."""
import os
import sys
from dataclasses import replace

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from sweeprb import ASIA, NY, Params, run, metrics, to_df
from data import load

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")
PNG_DIR = os.environ.get("SRB_PNG_DIR", OUT)
os.makedirs(OUT, exist_ok=True); os.makedirs(PNG_DIR, exist_ok=True)

SYMBOLS = ["EURUSD", "XAUUSD", "NAS100", "BTCUSD"]
SMT_PAIR = {"EURUSD": "GBPUSD", "NAS100": "US500", "BTCUSD": "ETHUSD"}
PRESET_NAME = {ASIA: "Asia", NY: "NY"}


def fmt(m):
    pf = "inf" if m["pf"] == np.inf else f"{m['pf']:.2f}"
    return (f"| {m['trades']} | {m['win_rate']:.1f}% | {m['avg_r']:+.3f} | {pf} | "
            f"{m['max_dd_pct']:.1f}% | {m['net_pct']:+.1f}% |")


def r_stats(df):
    if df.empty:
        return dict(trades=0, win_rate=np.nan, avg_r=np.nan, pf=np.nan, sum_r=0)
    gp = df.r[df.r > 0].sum(); gl = -df.r[df.r < 0].sum()
    return dict(trades=len(df), win_rate=(df.r > 0).mean() * 100, avg_r=df.r.mean(),
                pf=gp / gl if gl > 0 else np.inf, sum_r=df.r.sum())


rows, md = [], []
curves = {}
monthly = {}
period = {}
for sym in SYMBOLS:
    m1 = load(sym)
    t0, t1 = pd.to_datetime(m1.t.iloc[0], unit="s"), pd.to_datetime(m1.t.iloc[-1], unit="s")
    period[sym] = (t0, t1)
    mid = int(m1.t.iloc[0] + (m1.t.iloc[-1] - m1.t.iloc[0]) / 2)
    for preset in (ASIA, NY):
        for be in (True, False):
            p = Params(preset=preset, break_even=be)
            tr, st = run(sym, p)
            m = metrics(tr)
            name = f"{sym} {PRESET_NAME[preset]} BE={'on' if be else 'off'}"
            df = to_df(tr)
            h1 = r_stats(df[df.signal_time < pd.to_datetime(mid, unit='s')]) if not df.empty else r_stats(df)
            h2 = r_stats(df[df.signal_time >= pd.to_datetime(mid, unit='s')]) if not df.empty else r_stats(df)
            rows.append(dict(config=name, group="base", symbol=sym, preset=PRESET_NAME[preset], be=be, **m,
                             h1_trades=h1["trades"], h1_avg_r=h1["avg_r"], h1_pf=h1["pf"],
                             h2_trades=h2["trades"], h2_avg_r=h2["avg_r"], h2_pf=h2["pf"], **st))
            curves[name] = df
            if not df.empty:
                g = df.groupby(df.exit_time.dt.to_period("M"))
                monthly[name] = pd.DataFrame({"trades": g.size(), "wins": g.apply(lambda x: (x.pnl > 0).sum()),
                                              "sum_R": g.r.sum().round(2), "pnl_$": g.pnl.sum().round(0)})
                df.to_csv(os.path.join(OUT, f"trades_{sym}_{PRESET_NAME[preset]}_BE{'on' if be else 'off'}.csv"),
                          index=False)
            print(name, m, flush=True)

    # --- variants (default BE=on, like the EA)
    for preset in (ASIA, NY):
        base = Params(preset=preset)
        variants = {
            "RR=1.5": replace(base, rr=1.5), "RR=3": replace(base, rr=3.0),
            "MinWick=30": replace(base, min_wick_pct=30), "MinWick=50": replace(base, min_wick_pct=50),
            "PendingBars=12": replace(base, pending_bars=12),
            "No confluence filter": replace(base, use_fvg=False, use_ifvg=False, use_ob=False),
            "Zero spread": replace(base, spread_mult=0.0),
            "Spread x2": replace(base, spread_mult=2.0),
            "Optimistic intrabar fills": replace(base, pessimistic=False),
            "Optimistic intrabar + zero spread": replace(base, pessimistic=False, spread_mult=0.0),
        }
        if sym in SMT_PAIR:
            variants[f"+SMT vs {SMT_PAIR[sym]}"] = replace(base, smt_symbol=SMT_PAIR[sym])
            variants[f"SMT only vs {SMT_PAIR[sym]}"] = replace(base, smt_symbol=SMT_PAIR[sym], use_fvg=False,
                                                               use_ifvg=False, use_ob=False)
        for vname, vp in variants.items():
            tr, st = run(sym, vp)
            m = metrics(tr)
            rows.append(dict(config=f"{sym} {PRESET_NAME[preset]} BE=on {vname}", group="variant", symbol=sym,
                             preset=PRESET_NAME[preset], be=True, variant=vname, **m, **st))
            print(sym, PRESET_NAME[preset], vname, m, flush=True)

res = pd.DataFrame(rows)
res.to_csv(os.path.join(OUT, "summary.csv"), index=False)

# --- equity curves
for ext in ("png", "svg"):
    fig, axes = plt.subplots(2, 2, figsize=(14, 9), sharey=False)
    for ax, sym in zip(axes.flat, SYMBOLS):
        for name, df in curves.items():
            if not name.startswith(sym + " "):
                continue
            if df.empty:
                continue
            x = [period[sym][0]] + list(df.exit_time)
            y = [10_000] + list(df.balance_after)
            ax.step(x, y, where="post", label=name.replace(sym + " ", ""), lw=1.3)
        ax.axhline(10_000, color="grey", lw=0.8, ls="--")
        ax.set_title(f"{sym} – SweepRB sim (start $10k, 1% risk)")
        ax.legend(fontsize=8); ax.grid(alpha=0.3)
        ax.tick_params(axis="x", labelrotation=30, labelsize=8)
    fig.tight_layout()
    d = PNG_DIR if ext == "png" else OUT
    fig.savefig(os.path.join(d, f"equity_curves.{ext}"), dpi=110)
    plt.close(fig)
    for sym in SYMBOLS:
        fig, ax = plt.subplots(figsize=(10, 5))
        for name, df in curves.items():
            if name.startswith(sym + " ") and not df.empty:
                ax.step([period[sym][0]] + list(df.exit_time), [10_000] + list(df.balance_after), where="post",
                        label=name.replace(sym + " ", ""), lw=1.3)
        ax.axhline(10_000, color="grey", lw=0.8, ls="--"); ax.grid(alpha=0.3); ax.legend()
        ax.set_title(f"{sym} – SweepRB_EA Python simulation, equity from $10k")
        fig.tight_layout()
        fig.savefig(os.path.join(d, f"equity_{sym}.{ext}"), dpi=110)
        plt.close(fig)

# --- markdown
L = []
L.append("# SweepRB_EA backtest results (Python simulation)\n")
L.append("Generated by `run_all.py`. Start balance $10,000, 1% risk per trade, EA default inputs unless stated.\n")
L.append("## Data periods (New York time)\n")
for s, (a, b) in period.items():
    L.append(f"- **{s}**: {a:%Y-%m-%d} → {b:%Y-%m-%d}")
L.append("\n## Base configurations\n")
L.append("| Config | Trades | Win rate | Avg R | Profit factor | Max DD | Net return |")
L.append("|---|---|---|---|---|---|---|")
for r in rows:
    if r["group"] == "base":
        L.append(f"| {r['config']} " + fmt(r))
L.append("\n## Robustness: first half vs second half of the period (R-based, same run)\n")
L.append("| Config | H1 trades | H1 avg R | H1 PF | H2 trades | H2 avg R | H2 PF |")
L.append("|---|---|---|---|---|---|---|")
for r in rows:
    if r["group"] == "base":
        f = lambda v: "inf" if v == np.inf else ("n/a" if pd.isna(v) else f"{v:.2f}")
        L.append(f"| {r['config']} | {r['h1_trades']} | {f(r['h1_avg_r'])} | {f(r['h1_pf'])} | "
                 f"{r['h2_trades']} | {f(r['h2_avg_r'])} | {f(r['h2_pf'])} |")
L.append("\n## Parameter / cost variations (break-even on, EA default otherwise)\n")
L.append("| Config | Trades | Win rate | Avg R | Profit factor | Max DD | Net return |")
L.append("|---|---|---|---|---|---|---|")
for r in rows:
    if r["group"] == "variant":
        L.append(f"| {r['config']} " + fmt(r))
L.append("\n## Monthly breakdown (by exit month)\n")
for name, mdf in monthly.items():
    L.append(f"### {name}\n")
    L.append("| Month | Trades | Wins | Sum R | P&L $ |")
    L.append("|---|---|---|---|---|")
    for idx, rr in mdf.iterrows():
        L.append(f"| {idx} | {rr.trades} | {rr.wins} | {rr.sum_R:+.2f} | {rr['pnl_$']:+.0f} |")
    L.append("")
L.append("\n## Signal funnel (base configs)\n")
L.append("| Config | 5m sweep-and-close-inside bars seen while flat | Wick OK but rejected by 15m confluence | Orders placed | Market fills | Expired unfilled | Killed (TP hit first) | Killed (window end) |")
L.append("|---|---|---|---|---|---|---|---|")
for r in rows:
    if r["group"] == "base":
        L.append(f"| {r['config']} | {r['sweeps']} | {r['no_conf']} | {r['placed']} | {r['market']} | {r['expired']} | {r['tp_killed']} | {r['window_killed']} |")
open(os.path.join(OUT, "RESULTS_TABLES.md"), "w").write("\n".join(L) + "\n")
print("done")
