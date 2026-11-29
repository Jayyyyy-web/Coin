"""Build the scorecard CSV, the summary charts and the tables used in TRADER_STRATEGIES.md."""
import glob, os
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import common as C, strategies as S

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, "..", "results", "traders")
PNG = os.path.abspath(os.path.join(HERE, "..", ".."))

d = pd.concat([pd.read_csv(f) for f in sorted(glob.glob(os.path.join(RES, "summary_*.csv")))], ignore_index=True)
tr = pd.concat([pd.read_csv(f) for f in sorted(glob.glob(os.path.join(RES, "trades_*.csv.gz")))], ignore_index=True)

# z-score of the strategy's mean R against the matched random benchmark mean
z = []
for _, r in d.iterrows():
    t = tr[(tr.strategy == r.strategy) & (tr.symbol == r.symbol)].R
    if len(t) > 2:
        se = t.std(ddof=1) / np.sqrt(len(t))
        z.append(((r.all_avgR - r.all_rand_avgR) / se, (r.all_avgR - r.all_randside_avgR) / se))
    else:
        z.append((np.nan, np.nan))
d["z_vs_rand"] = [a for a, b in z]; d["z_vs_randside"] = [b for a, b in z]


def verdict(r):
    if not r.all_trades or r.all_trades < 30:
        return "too few trades"
    signs = r["2015-20_avgR"] > 0 and r["2021-26_avgR"] > 0
    beat = r.all_p_vs_rand < 0.05 and r.all_p_vs_randside < 0.05 and r["2021-26_p_vs_rand"] < 0.05
    if r.all_avgR > 0 and signs and beat and r.all_trades >= 100:
        return "PASS" + (" (survives Bonferroni)" if min(r.z_vs_rand, r.z_vs_randside) > 3.66 else "")
    if r.all_avgR > 0 and signs and beat:
        return "lead (small sample)"
    if r.all_avgR > 0 and signs:
        return "positive, not better than random"
    if r.all_avgR > 0:
        return "positive overall, fails a half"
    return "FAIL"


d["verdict"] = d.apply(verdict, axis=1)
d = d.sort_values("all_avgR", ascending=False)
d.to_csv(os.path.join(RES, "scorecard_all.csv"), index=False)

# ----- markdown tables
def fmt(x, nd=2, pct=False):
    if pd.isna(x):
        return "–"
    return f"{x:.{nd}f}" + ("%" if pct else "")


def table(df):
    head = ("| # | Strategy | Market | Native | Trades | Win % | Avg R | PF | Max DD | Net | Avg R 15–20 | Avg R 21–26 | Avg R 25–26 "
            "| Random (dir / side) | p vs random (dir / side) | Verdict |\n|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|\n")
    rows = []
    for i, (_, r) in enumerate(df.iterrows(), 1):
        rows.append(f"| {i} | {r.strategy} | {r.symbol} | {'yes' if r.native else ''} | {int(r.all_trades) if not pd.isna(r.all_trades) else 0} "
                    f"| {fmt(r.all_win, 0)} | {fmt(r.all_avgR, 3)} | {fmt(r.all_pf)} | {fmt(r.all_mdd, 0, True)} | {fmt(r.all_net, 0, True)} "
                    f"| {fmt(r['2015-20_avgR'], 3)} | {fmt(r['2021-26_avgR'], 3)} | {fmt(r['2025-26_avgR'], 3)} "
                    f"| {fmt(r.all_rand_avgR, 3)} / {fmt(r.all_randside_avgR, 3)} | {fmt(r.all_p_vs_rand, 3)} / {fmt(r.all_p_vs_randside, 3)} | {r.verdict} |")
    return head + "\n".join(rows) + "\n"


with open(os.path.join(RES, "SCORECARD_TOP.md"), "w") as f:
    f.write(table(d.head(25)))
with open(os.path.join(RES, "SCORECARD_NATIVE.md"), "w") as f:
    f.write(table(d[d.native]))
with open(os.path.join(RES, "SCORECARD_ALL.md"), "w") as f:
    f.write(table(d))

# ----- chart 1: heat map of avg R
strats = list(S.STRATEGIES.keys()); syms = C.SYMBOLS
M = np.full((len(strats), len(syms)), np.nan); V = [["" for _ in syms] for _ in strats]
for _, r in d.iterrows():
    i, j = strats.index(r.strategy), syms.index(r.symbol)
    M[i, j] = r.all_avgR
    V[i][j] = "*" if r.verdict.startswith("PASS") else ("+" if r.verdict.startswith("lead") else "")
order = np.argsort(-np.nanmean(M, 1))
fig, ax = plt.subplots(1, 2, figsize=(17, 10), gridspec_kw={"width_ratios": [1.25, 1]})
im = ax[0].imshow(np.clip(M[order], -0.4, 0.4), cmap="RdYlGn", vmin=-0.4, vmax=0.4, aspect="auto")
ax[0].set_xticks(range(len(syms))); ax[0].set_xticklabels(syms)
ax[0].set_yticks(range(len(strats))); ax[0].set_yticklabels([strats[i] for i in order])
for a, i in enumerate(order):
    for j in range(len(syms)):
        if np.isfinite(M[i, j]):
            ax[0].text(j, a, f"{M[i, j]:+.2f}{V[i][j]}", ha="center", va="center", fontsize=8)
ax[0].set_title("Average R per trade after costs, 2015–2026 (BTC 2017–2026)\n* = positive in both halves AND beats both random benchmarks, + = same but < 100 trades")
fig.colorbar(im, ax=ax[0], fraction=0.03)
# chart 1b: in-sample vs out-of-sample avg R scatter
x = d["2015-20_avgR"].clip(-1, 1.5); y = d["2021-26_avgR"].clip(-1, 1.5)
cols = np.where(d.verdict.str.startswith("PASS"), "tab:green", np.where(d.verdict.str.startswith("lead"), "tab:orange", "tab:gray"))
ax[1].scatter(x, y, c=cols, s=np.clip(d.all_trades, 20, 3000) / 15, alpha=0.7)
ax[1].axhline(0, c="k", lw=0.6); ax[1].axvline(0, c="k", lw=0.6)
for _, r in d[d.verdict.str.startswith(("PASS", "lead"))].iterrows():
    ax[1].annotate(f"{r.strategy.split()[0]} {r.symbol}", (min(max(r['2015-20_avgR'], -1), 1.5), min(max(r['2021-26_avgR'], -1), 1.5)), fontsize=7)
ax[1].set_xlabel("avg R 2015–2020 (in-sample half)"); ax[1].set_ylabel("avg R 2021–2026 (out-of-sample half)")
ax[1].set_title("Each dot = one strategy × market (size = trades)\ngreen = PASS, orange = small-sample lead")
plt.tight_layout()
for p in (os.path.join(PNG, "r4_trader_scorecard.png"), os.path.join(RES, "r4_trader_scorecard.svg")):
    plt.savefig(p, dpi=110)
plt.close()

# ----- chart 2: equity curves of the passing families
show = [("Connors RSI(2)", "US500"), ("Qullamaggie breakout", "BTCUSD"), ("Qullamaggie breakout", "US500"),
        ("Qullamaggie breakout", "NAS100"), ("Ali Khan DRT", "EURUSD"), ("Ali Khan DRT", "US500"), ("Casper SMC OB", "XAUUSD")]
pas = d[d.verdict.str.startswith(("PASS", "lead")) | d.apply(lambda r: (r.strategy, r.symbol) in show, axis=1)]
fig, ax = plt.subplots(figsize=(13, 6.5))
for _, r in pas.iterrows():
    t = tr[(tr.strategy == r.strategy) & (tr.symbol == r.symbol)].sort_values("t")
    eq = 10_000 * np.cumprod(1 + 0.01 * t.R.values)
    ax.plot(pd.to_datetime(t.t, unit="s"), eq, label=f"{r.strategy} · {r.symbol} ({len(t)} tr) [{r.verdict}]", lw=2.2 if r.verdict.startswith("PASS") else 1.0)
ax.set_yscale("log"); ax.axhline(10_000, c="k", lw=0.6); ax.axvline(pd.Timestamp("2021-01-01"), c="k", ls="--", lw=0.8)
ax.set_title("Best-looking pairs: $10k at 1% risk per trade, after costs (log scale). Dashed = start of 2021-26 half")
ax.legend(fontsize=8, ncol=2); plt.tight_layout()
for p in (os.path.join(PNG, "r4_passing_equity.png"), os.path.join(RES, "r4_passing_equity.svg")):
    plt.savefig(p, dpi=110)
plt.close()
print(d.verdict.value_counts())
print(d[d.verdict.str.startswith(("PASS", "lead", "positive"))][["strategy", "symbol", "all_trades", "all_avgR", "2015-20_avgR", "2021-26_avgR", "2025-26_avgR", "z_vs_rand", "z_vs_randside", "verdict"]].round(3).to_string())
