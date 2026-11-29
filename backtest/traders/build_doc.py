"""Assemble backtest/TRADER_STRATEGIES.md from the spec header and the generated tables."""
import os
import pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(H, "..", "results", "traders")
head = open(os.path.join(H, "doc_head.md")).read()
top = open(os.path.join(R, "SCORECARD_TOP.md")).read()
nat = open(os.path.join(R, "SCORECARD_NATIVE.md")).read()
rb = pd.read_csv(os.path.join(R, "robustness.csv"))
syn = pd.read_csv(os.path.join(R, "synthetic_null.csv"))
d = pd.read_csv(os.path.join(R, "scorecard_all.csv"))

g = d.groupby("strategy").agg(pos=("all_avgR", lambda x: int((x > 0).sum())), mean=("all_avgR", "mean"),
                              oos=("2021-26_avgR", "mean"), trades=("all_trades", "sum")).sort_values("mean", ascending=False)
fam = "| Strategy | Markets with avg R > 0 (of 7) | Mean avg R, all 7 markets | Mean avg R 2021–26 | Total trades |\n|---|---|---|---|---|\n"
fam += "\n".join(f"| {i} | {r.pos} | {r['mean']:+.3f} | {r.oos:+.3f} | {int(r.trades)} |" for i, r in g.iterrows()) + "\n"

rbt = "| Strategy | Market | Test | Trades | Avg R | 2015–20 | 2021–26 |\n|---|---|---|---|---|---|---|\n"
rbt += "\n".join(f"| {r.strategy} | {r.symbol} | {r.test} | {r.trades} | {r.avgR:+.3f} | {r.is_:+.3f} | {r.oos:+.3f} |" for _, r in rb.iterrows()) + "\n"

sg = syn.groupby(["strategy", "sub"]).agg(trades=("trades", "sum"), avgR=("avgR", "mean"), z=("z", "mean")).unstack("sub")
synt = "| Strategy | coarse ticks (6/min) avg R | z | fine ticks (60/min) avg R | z |\n|---|---|---|---|---|\n"
for s, r in sg.iterrows():
    synt += f"| {s} | {r[('avgR', 6)]:+.3f} | {r[('z', 6)]:+.1f} | {r[('avgR', 60)]:+.3f} | {r[('z', 60)]:+.1f} |\n"

body = f"""## Scorecard

Ranked by average R per trade after costs, over the whole sample. Net and max drawdown use 1% risk per trade, compounded from $10k. "Random (dir / side)" is the average R of the matched random benchmarks. The full 140-row table is in `results/traders/SCORECARD_ALL.md` and `scorecard_all.csv`.

### Top 25 of 140

{top}
### Every strategy on its native markets

{nat}
### By strategy family (all 7 markets)

{fam}
![scorecard](results/traders/r4_trader_scorecard.svg)

## Is anything positive out-of-sample, after costs, and better than random?

* **Connors RSI(2) on US500: yes, barely.** It is the only PASS.
  * 147 trades, 72% winners, +0.10R a trade.
  * The 2015–20 half is flat (+0.02R); 2021–26 is +0.17R and 2025–26 is +0.20R.
  * It beats random-direction (p = 0.005) and same-direction random (p = 0.02). The z-scores are 3.0 and 2.2, below the 3.66 Bonferroni bar.
  * It survives doubled costs (+0.098R) and a 5-minute delay (+0.096R), and the flipped version loses (−0.13R).
  * In money it is small: +16% total over 12 years at 1% risk. R here is measured against a wide 3 × ATR disaster stop, so you could size it larger, at the cost of fatter losses.
  * On NAS100 it is weaker (+0.04R, negative in 2015–20), and on FX and gold it doesn't work.
  * This matches the published record: a real but fading index mean-reversion effect.
* **Ali Khan DRT (EURUSD +0.15R, US500 +0.10R)** beats random overall, but it lost money in 2015–20 (−0.02R and −0.11R) and made it all in 2021–26 (+0.32R and +0.28R). That is a regime split, not a stable edge. On EURUSD it also halves with doubled spread (+0.06R).
* **Qullamaggie breakout (BTC +2.03R, US500 +0.81R, NAS100 +0.79R)** is positive in both halves, but each market has only 49–75 trades.
  * Same-direction random entries with the same stop and exits make +0.70R, +0.33R and +0.48R respectively.
  * Its edge over buying random days in a bull market is not significant (p = 0.09–0.21).
  * Roughly: it's a decent way to be long a trending market, but not proof of timing skill.
* **Everything else fails.**
  * The ICT/SMC and opening-range models lost money on 75 of their 77 strategy-and-market tests: Silver Bullet, 2022, Judas, TJR, Powell, Casper, Mentfx, Waqar, JDun, Umar and Aziz.
  * The two exceptions are BTC results of +0.01R and +0.02R, which is noise.
  * Only 4 of the 77 were positive in the 2021–26 half, all at +0.04R or less, and 9 were positive in 2025–26.
  * Their losses roughly match their random twins, so the entry logic itself adds about nothing. The losses are mostly the cost of trading tight intraday stops.
  * This agrees with the independent tests I found: [Telonics' 22 readings of TJR](https://telonicstrading.com/research-tjr.html) (none significant), [Market Monarch's 10 AM model study](https://www.marketmonarch.co/10am-quant-research) (−0.13R a trade) and the [ORB replication](https://kruegeralgorithms.com/en/research/opening-range-breakout-paper-replication) (net zero).

![equity of the best-looking pairs (only Connors US500 passes)](results/traders/r4_passing_equity.svg)

## Stress tests on the best-looking pairs

* **cost2x:** doubled spread.
* **delay5:** entry 5 minutes late.
* **flip:** opposite direction, same stop distance and target in R. A real edge should lose here. The flip test for limit-entry strategies such as Ali Khan becomes a stop order and fills rarely, so ignore it there.

{rbt}
## How the code was checked

1. **Look-ahead, coarse:** every strategy was rebuilt on data cut off at two dates (`lookahead_check.py`). Every order before the cut is identical.
2. **Look-ahead, strict:** for 12 sampled orders per strategy, every bar from the order's activation onward was replaced with a different random continuation, and the strategy was rebuilt (`causal_check.py`). Order fields must not change.
   * This is the check that caught the leak in Casper, Mentfx and Ali Khan: a skip-ahead loop made one setup's selection depend on another setup's future.
   * After the fix, 0 of 12 orders change for every strategy.
3. **Engine bias:** every strategy was run with zero costs on synthetic random walks, where no edge can exist (`synthetic_check.py`). It was also checked against an independent tick-by-tick re-simulation.
   * With coarse ticks (6 price steps a minute), fixed stop fills look optimistic. Price jumps past the stop, but the fill is recorded at the stop, so tight-stop strategies get a fake +0.1R. With fine ticks (60/min) the bias mostly disappears.
   * Waqar's 5-pip scalp still shows about +0.09R of this bias. That means its real-data loss of −0.19 to −0.33R is probably *understated*.
   * Turtle Soup's results are dominated by a few huge winners (its stop at the day's low is tiny), so its averages are noisy in both directions.

{synt}
## Caveats (read these before trusting any number)

* **Coding discretionary methods is lossy.**
  * ICT, TJR, Casper, Mentfx, Waqar, Powell and Ali Khan all lean on judgement: higher-timeframe "draw on liquidity", which order block is "valid", SMT divergence, news, and "clean" price action.
  * I kept each educator's stated mechanics and dropped the parts that can't be pinned down, marked [D] above. A skilled discretionary trader may filter out many of the losing trades here.
  * The fair reading: **the mechanical core of these setups has no edge on its own.** Any edge has to come from the discretion, and a backtest can't verify that. Independent mechanical tests of TJR and the 10 AM model found the same.
* **Interpretation choices.**
  * Where a rule was vague I picked one reading and did not tune it. Examples: the chart timeframe, the "nearest liquidity" target with a 2R fallback, and the ATR-scaled thresholds for Powell.
  * Telonics tried 22 readings of TJR and none worked, so this is unlikely to be the reason everything fails, but a different reading would give different numbers.
* **Data and costs.**
  * Bid-only HistData bars with constant spreads. Real spreads widen at news and rollover, and stops slip. Index CFDs aren't the same as NQ/ES futures (session gaps, contract rolls).
  * Strategies built for stocks (Aziz, Umar, Qullamaggie, Ross Cameron) were run on index/BTC proxies, which is not their real habitat.
  * There is a 3-month HistData gap in 2023. BTC data starts in 2017-08 and is spot, not perpetuals.
* **Statistics.**
  * 140 tests at p < 0.05 would give about 7 false positives by luck alone. Only one test passed, and not at the corrected bar.
  * Daily strategies have few trades (37–150), so their averages are noisy. The Holy Grail on NAS100 (+1.35R on 37 trades, all of it in 2021–26) is a good example of a number to ignore.
* **Compounding inflates "Net %".** With thousands of trades at 1% risk, small average-R differences compound into huge percentage swings. Compare strategies by average R and its consistency, not by net return.

## Files

* `traders/common.py`: data loading (adds BTC 2017+), resampling, indicators, the numba fill engine, random benchmarks and metrics.
* `traders/strategies.py`: the 20 strategy functions and the native-market map.
* `traders/run_symbol.py SYMBOL`: runs all strategies on one market and writes `results/traders/summary_*.csv` and the trade lists. Only the merged `scorecard_all.csv` is committed; the per-market files stay on the box.
* `traders/make_report.py`: the scorecard CSV and markdown tables, plus the charts (PNG on the box, SVG here).
* `traders/robustness.py`, `lookahead_check.py`, `causal_check.py` and `synthetic_check.py`: the checks above.
* `traders/build_doc.py`: rebuilds this file.

Reproduce:
1. Fetch the data with `fetch_data.sh`.
2. Fetch BTC 2017–2020:
   `for y in 2017 2018 2019 2020; do for m in 01 ... 12; do curl -O https://data.binance.vision/data/spot/monthly/klines/BTCUSDT/1m/BTCUSDT-1m-$y-$m.zip; done; done`
   Unzip into `data/binance/older/`.
3. Run: `cd backtest/traders && for s in EURUSD GBPUSD USDJPY XAUUSD NAS100 US500 BTCUSD; do python run_symbol.py $s; done && python make_report.py && python build_doc.py`
   Requirements: `numba` on top of `requirements.txt`.
"""
open(os.path.join(H, "..", "TRADER_STRATEGIES.md"), "w").write(head + body)
print("written", len(head + body))
