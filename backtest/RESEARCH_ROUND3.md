# Round 3: our own research, plus quick tests of new candidates

Branch `backtest-sim` only. Date: 29 Nov 2026 (Asia/Taipei). Every number below is **after costs** unless it is marked gross. The engine, fills and costs are the same as rounds 1 and 2:

- Bid data, with ask = bid + a constant spread.
- Pessimistic same-minute rules.
- The Asia preset uses the strict spread multipliers.

## Short answer

**Nothing we tested passed every check.** Four results matter:

- **Candidate A, sweep continuation with an ATR stop.** It looked good on 2025–26, the period the grid was tuned on: 47 of 144 variants were positive in both halves. On the unseen years it fails.
  - Run on 2015–2024 with fixed settings, it loses in 15 of 16 cells.
  - Gross of costs, its edge is under 0.1R almost everywhere.
  - The one survivor is XAUUSD NY with the sweep signal: +0.02R a trade over 12 years, a 43% drawdown, and a losing 2015–2020. It beats a random-direction control at p ≈ 0.03, but that is 1 of 4 cells tested. Not tradeable.
- **Candidate B, noise-area intraday momentum (Zarattini/Aziz/Barbon), NAS100 CFD, NY session.** This is the only strategy with an edge that is robust to parameters over 2015–2026:
  - All 18 parameter variants are positive, with Sharpe 0.34–0.58 at about 4% a year unlevered.
  - 15 of 18 are positive in both 2015–20 and 2021–26.
  - It is thin: 1–2.4 bp a trade net, and doubling the spread takes it to Sharpe 0.15.
  - **All 18 variants lose in 2025–26**, the period after publication. That matches the independent out-of-sample replication (Paz Serpa 2026).
  - XAUUSD is negative in all variants and US500 is marginal. Both match ripbacktest.
- **Two caveats on the sources and data.**
  - The best independent evidence is ripbacktest's: noise area passes on **NQ futures** (gross about 10.8× costs), not on CFDs.
  - Our CFD data and spreads are a worse venue than NQ/MNQ futures.
- **Recommendation.** If Jay wants a next EA, build **noise-area momentum for NAS100 / MNQ, NY session only**, and run it as a demo or forward test first. Do not use it on a paid prop challenge yet. Section 5 explains why, and when to stop.

## 1. Research shortlist, ranked

Evidence quality: **A** = independent out-of-sample and after costs; **B** = one strong study plus partial replication; **C** = weak, or fails after costs. These are the sources I opened and read this round:

| # | Idea | Evidence | What the sources say | Fit for an MT5 / prop EA |
|---|---|---|---|---|
| 1 | Intraday momentum / noise area, equity index, NY session | **B, decaying** | Gao/Han/Li/Zhou (JFE 2018) first-half-hour effect. Baltussen/Da/Lammers/Martens [JFE 2021](https://academicweb.nd.edu/~zda/intramom.pdf): 60+ futures 1974–2020, gamma-hedging story, out-of-sample R² > 0 for 14 of 17 equity futures. Zarattini/Aziz/Barbon (SSRN 4824172): SPY 2007–24, 19.6% a year, Sharpe 1.33. **Independent:** [ripbacktest](https://ripbacktest.com/posts/intraday-momentum-strategy-papers/) (34 versions) says it passes only on NQ, NY session (+$154 a trade net, 1,504 trades, every year 2020–26 positive), and fails on ES, gold, BTC, Asia and London. [Paz Serpa 2026 out-of-sample](https://wato.it.com/papers/spy-intraday-momentum-oos-2026.pdf): replicates in-sample (Sharpe 1.34), but out-of-sample May 2024–Mar 2026 gives Sharpe 0.39 and 2025 −2.7%. | Good fit: 1–3 trades a day, NY session, futures or index CFD. |
| 2 | Time-series momentum / vol-scaled trend (daily) | A over the long run, weak lately | A large literature. My notes put post-2010 Sharpe at about 0.4, against about 1.0 before; I did not reopen a source for that this round. | Too slow for a fast prop pass. Fine as a diversifier. |
| 3 | Sweep continuation (enter with the break, ATR stop) | **C** (our own test only) | No literature found; tested here. | It fails out of sample (see section 2). |
| 4 | Gold reopen drift, 16:55–19:00 NY | C | [Liquidity Hunters](https://liquidityhunters.cl/en/studies/gold-trading-sessions/): t ≈ 4, but mostly carry. The CFD makes about 1.2% a year, Sharpe 0.26, after swap. The NY-vs-overnight effect, first-30-minute momentum and London-fix effects do not hold. | Not worth an EA. |
| 5 | Intraday BTC time-series momentum | C | Shen et al. (Financial Review 2022): break-even cost 3–10 bp, below retail fees. | No. |

**Rejected after reading** (after-cost or post-publication evidence is negative):

- **Overnight drift and the last-half-hour effect on ES.** Both vanished after publication and never covered costs ([Perfiltrade before/after data](https://www.perfiltrade.com/datos/en/efectos-famosos-antes-despues.csv)). The NY Fed Liberty Street 2026 piece says the overnight drift has been gone since 2021.
- **FX local-hours depreciation.** Breedon–Ranaldo ([QMUL WP 694](https://www.qmul.ac.uk/sef/media/econ/research/workingpapers/2012/items/wp694.pdf)) returns are about zero or negative after costs.
- **London and Asian range breakouts on FX.** Unprofitable after spread (ripbacktest GBPUSD; backtestingmax).
- **Opening range breakout (ORB).** ripbacktest's ORB reproduced but did not beat a random control. The QQQ ORB replication (github giovannibrusco) collapses once slippage is added.
- **Gao first-half-hour momentum on ES/NQ, 2020–26.** It loses even before costs (ripbacktest).
- **Excluded by the brief:** plain SweepRB, the regular fix reversals, RSI2 on CFDs, funding arbitrage and 0DTE.

## 2. Candidate A: sweep continuation (enter with the break, ATR stop)

Script: `r3_sweep_continuation.py`.

How the trade works:

- The SweepRB range and sweep are detected as before, but the trade goes **with** the break direction.
- The stop is `k × ATR(14)` of closed 15m bars, and the target is `RR × stop`. Break-even is off.
- Signals:
  - `sweep` = the first poke beyond the range.
  - `close` = a 5m close beyond the range.

### 2a. The 2025–26 grid (in-sample)

The grid has 144 variants: 4 symbols × 2 presets × 2 signals × k ∈ {1, 1.5, 2} × RR ∈ {1.5, 2, 3}.

- 80 of 144 have average R > 0, and 47 are positive in both halves.
- EURUSD is negative in every variant.
- The best cell is BTC NY sweep, k 1.5, RR 3: +0.20R. That figure is cherry-picked.

The middle setting below (k 1.5, RR 2) was **fixed before** the long-history test. h1 and h2 are the average R in each half of 2025–26.

| symbol   | preset   | signal   |   trades |   avg_r |   max_dd |   net_pct |   h1_r |   h2_r |
|:---------|:---------|:---------|---------:|--------:|---------:|----------:|-------:|-------:|
| EURUSD   | Asia     | sweep    |      221 |   -0.27 |    47.69 |    -45.6  |  -0.18 |  -0.37 |
| EURUSD   | Asia     | close    |      425 |   -0.22 |    66.35 |    -62.59 |  -0.17 |  -0.27 |
| EURUSD   | NY       | sweep    |      174 |   -0.29 |    43.95 |    -40.6  |  -0.32 |  -0.27 |
| EURUSD   | NY       | close    |      307 |   -0.15 |    42.65 |    -38    |  -0.17 |  -0.12 |
| XAUUSD   | Asia     | sweep    |      338 |   -0.09 |    31.82 |    -23.49 |  -0.01 |  -0.16 |
| XAUUSD   | Asia     | close    |      512 |   -0.09 |    42.29 |    -36.7  |  -0    |  -0.17 |
| XAUUSD   | NY       | sweep    |      189 |    0.09 |    11.28 |     13.65 |   0.16 |   0    |
| XAUUSD   | NY       | close    |      339 |    0.08 |    16.35 |     25    |   0.07 |   0.09 |
| NAS100   | Asia     | sweep    |      216 |    0.08 |    16.19 |     16.04 |   0.14 |   0.03 |
| NAS100   | Asia     | close    |      331 |    0.05 |    30.27 |     13.8  |   0.21 |  -0.07 |
| NAS100   | NY       | sweep    |      259 |    0.05 |    21.47 |     10.45 |   0.1  |   0    |
| NAS100   | NY       | close    |      468 |    0.06 |    28.85 |     26.65 |   0.21 |  -0.09 |
| BTCUSD   | Asia     | sweep    |      243 |   -0.04 |    26.05 |    -11.9  |   0.02 |  -0.12 |
| BTCUSD   | Asia     | close    |      461 |    0    |    28.28 |     -4.12 |   0.03 |  -0.03 |
| BTCUSD   | NY       | sweep    |      295 |    0.12 |    17.75 |     35.43 |   0.11 |   0.12 |
| BTCUSD   | NY       | close    |      538 |    0.07 |    20.71 |     34.52 |   0.07 |   0.06 |

### 2b. Out-of-sample on the long history, same fixed settings

Data: HistData 2015–2026 for XAU, NAS and EUR; Binance 2021–2026 for BTC. Full results are in `results/r3_long_check.csv`, the yearly breakdown in `r3_long_check_yearly.csv`, and the gross check in `r3_long_gross.csv`.

How to read the table:

- Risk is 1% of equity a trade, compounded, so −98% means the account was wiped out. After that it trades little or nothing, which is why later periods show few trades or `nan`.
- `gross_*` columns use zero spread and cover 2015–2024.

| symbol   | preset   | signal   |   trades |   avg_r |   max_dd |   net_pct |   2015-2020_r |   2021-2024_r |   2025-2026_r |   long_r |   short_r | pos_yrs   |   gross_2015_2020 |   gross_2021_2024 |
|:---------|:---------|:---------|---------:|--------:|---------:|----------:|--------------:|--------------:|--------------:|---------:|----------:|:----------|------------------:|------------------:|
| XAUUSD   | Asia     | sweep    |      915 |   -0.49 |    98.42 |    -98.42 |         -0.51 |         -0.37 |        nan    |    -0.54 |     -0.4  | 0/10      |             -0.09 |             -0    |
| XAUUSD   | Asia     | close    |     1005 |   -0.5  |    98.93 |    -98.93 |         -0.5  |         -1    |        nan    |    -0.58 |     -0.38 | 1/8       |              0.04 |              0.07 |
| XAUUSD   | NY       | sweep    |     1232 |    0.02 |    42.69 |     13.7  |         -0.05 |          0.11 |          0.09 |     0.07 |     -0.03 | 8/12      |              0.03 |              0.16 |
| XAUUSD   | NY       | close    |     2104 |   -0.02 |    65.67 |    -51.9  |         -0.06 |         -0.01 |          0.09 |     0.01 |     -0.06 | 4/12      |              0.03 |              0.06 |
| NAS100   | Asia     | sweep    |     1130 |   -0.21 |    92.87 |    -91.22 |         -0.34 |         -0.17 |          0.08 |    -0.19 |     -0.23 | 2/12      |              0.07 |             -0.03 |
| NAS100   | Asia     | close    |     1948 |   -0.18 |    97.86 |    -97.57 |         -0.28 |         -0.14 |          0.05 |    -0.18 |     -0.18 | 3/12      |              0.14 |             -0.05 |
| NAS100   | NY       | sweep    |     1638 |   -0.12 |    90.77 |    -88.65 |         -0.18 |         -0.12 |          0.05 |    -0.16 |     -0.09 | 2/12      |             -0.01 |             -0.09 |
| NAS100   | NY       | close    |     3002 |   -0.09 |    96.37 |    -94.86 |         -0.17 |         -0.03 |          0.06 |    -0.1  |     -0.08 | 2/12      |             -0.06 |              0    |
| EURUSD   | Asia     | sweep    |     1465 |   -0.32 |    98.9  |    -98.81 |         -0.27 |         -0.41 |         -0.3  |    -0.33 |     -0.31 | 0/12      |             -0.05 |             -0.12 |
| EURUSD   | Asia     | close    |     1636 |   -0.38 |    99.69 |    -99.68 |         -0.36 |         -0.45 |         -1.01 |    -0.38 |     -0.38 | 0/11      |             -0.12 |             -0.13 |
| EURUSD   | NY       | sweep    |     1043 |   -0.17 |    84.75 |    -84.15 |         -0.11 |         -0.19 |         -0.29 |    -0.2  |     -0.14 | 0/12      |             -0.06 |             -0.05 |
| EURUSD   | NY       | close    |     1839 |   -0.09 |    85.82 |    -84.71 |         -0.09 |         -0.08 |         -0.15 |    -0.11 |     -0.08 | 1/12      |             -0.02 |              0.02 |
| BTCUSD   | Asia     | sweep    |      806 |   -0.07 |    56.15 |    -45.69 |        nan    |         -0.08 |         -0.04 |    -0.06 |     -0.08 | 1/6       |            nan    |              0.03 |
| BTCUSD   | Asia     | close    |     1402 |   -0.09 |    78.78 |    -73.27 |        nan    |         -0.13 |          0    |    -0.08 |     -0.09 | 1/6       |            nan    |             -0.02 |
| BTCUSD   | NY       | sweep    |      873 |   -0.08 |    66.71 |    -52.91 |        nan    |         -0.17 |          0.12 |    -0.05 |     -0.1  | 2/6       |            nan    |              0    |
| BTCUSD   | NY       | close    |     1569 |   -0.03 |    74.3  |    -47.67 |        nan    |         -0.08 |          0.07 |    -0.07 |      0.01 | 3/6       |            nan    |              0.05 |

**Random-direction control.** Same entry timing, same ATR stop and target, random side; 100 seeds per cell (`r3_long_random_control.csv`).

| Cell (sweep signal, 2015–26) | Strategy average R | Control mean | Control 95th percentile |
|---|---|---|---|
| XAUUSD NY | **+0.024** | −0.042 | +0.012 (3% of seeds ≥ the strategy) |
| NAS100 NY | −0.124 | −0.116 | −0.070 |
| NAS100 Asia | −0.208 | −0.210 | −0.154 |
| BTCUSD NY | −0.076 | −0.090 | −0.031 |

**Reading:**

- The 2025–26 gains were the gold rally and NAS/BTC trend regime.
- On 2015–2024, NAS, EUR and BTC are no better than a coin flip with the same stop, and gross edges are under 0.1R.
- Only XAU NY sweep shows some direction skill: gross +0.16R in 2021–24, net +0.11R. But 2015–20 is negative, and the gain leans long (long +0.07R, short −0.03R), which matches gold's secular uptrend. **Verdict: not robust. Do not build.**
- Caveat: the flat spread in price units overstates costs in 2015–2017, when gold was about $1,200 and NAS about 4,500. The gross columns remove that, and the conclusion holds.

## 3. Candidate B: noise-area intraday momentum (index CFDs and gold)

Script: `r3_noise_area.py`. It follows Zarattini/Aziz/Barbon on 09:30–16:00 NY 1-minute bars (HistData CFD, 2015–2026):

- **Bands:** max(open, previous close) × (1 ± σ), where σ is the L-day average absolute move from the open to each minute.
- **Checks and fills:** the strategy checks every F minutes from 10:00. Fills are at the **next** 1-minute open, plus the full spread on every entry and exit.
- **Exits:** a trailing stop at the band or the VWAP proxy, and flat at 16:00.
- **Sizing:** "1x" means unlevered. "VT" is vol-targeted, min(4, 2% ÷ 14-day volatility), the same as the paper.
- **VWAP:** the CFDs have no volume, so the VWAP is a TWAP proxy.

The grid has 21 variants per symbol (L ∈ {10, 14, 20} × F ∈ {15, 30, 60} × VWAP on/off, plus long-only, spread ×2 and zero spread) across NAS100, US500 and XAUUSD: **63 in total**. Equity chart: `r3_noise_area_equity.svg` (PNG on the box).

| sym    |   L |   F | vwap   | long_only   |   spread× |   trades |   net bp/trade |   ann 1x % |   Sharpe |   ann VT % |   maxDD VT % |   Sh 15-20 |   Sh 21-26 |   Sh 25-26 |
|:-------|----:|----:|:-------|:------------|----------:|---------:|---------------:|-----------:|---------:|-----------:|-------------:|-----------:|-----------:|-----------:|
| NAS100 |  10 |  15 | True   | False       |         1 |     3531 |           1.02 |       3.58 |     0.47 |       6.7  |        42.25 |      -0.16 |       1.08 |      -0.45 |
| NAS100 |  10 |  15 | False  | False       |         1 |     3428 |           0.75 |       2.61 |     0.34 |       5.22 |        39.76 |      -0.13 |       0.8  |      -0.53 |
| NAS100 |  10 |  30 | True   | False       |         1 |     2610 |           1.48 |       3.78 |     0.49 |       7.27 |        36.24 |      -0.03 |       1.04 |      -0.31 |
| NAS100 |  10 |  30 | False  | False       |         1 |     2548 |           1.41 |       3.54 |     0.45 |       7.48 |        34.71 |       0.06 |       0.86 |      -0.29 |
| NAS100 |  10 |  60 | True   | False       |         1 |     1878 |           2.25 |       4.16 |     0.56 |       6.42 |        33.79 |       0.22 |       0.9  |      -0.58 |
| NAS100 |  10 |  60 | False  | False       |         1 |     1877 |           2.3  |       4.23 |     0.55 |       7.3  |        31.02 |       0.24 |       0.86 |      -0.51 |
| NAS100 |  14 |  15 | True   | False       |         1 |     3449 |           1.09 |       3.71 |     0.48 |       7.22 |        35.81 |       0.09 |       0.86 |      -0.61 |
| NAS100 |  14 |  15 | False  | False       |         1 |     3345 |           0.98 |       3.25 |     0.42 |       6.66 |        33.18 |       0.17 |       0.65 |      -0.65 |
| NAS100 |  14 |  30 | True   | False       |         1 |     2566 |           1.73 |       4.31 |     0.55 |       8.26 |        28.05 |       0.19 |       0.93 |      -0.34 |
| NAS100 |  14 |  30 | False  | False       |         1 |     2510 |           1.75 |       4.28 |     0.53 |       8.75 |        27.02 |       0.32 |       0.75 |      -0.34 |
| NAS100 |  14 |  60 | True   | False       |         1 |     1861 |           2.38 |       4.34 |     0.58 |       7    |        29.35 |       0.4  |       0.76 |      -0.98 |
| NAS100 |  14 |  60 | False  | False       |         1 |     1862 |           2.44 |       4.45 |     0.58 |       7.89 |        26.65 |       0.46 |       0.7  |      -0.91 |
| NAS100 |  20 |  15 | True   | False       |         1 |     3368 |           1.3  |       4.28 |     0.54 |       8.42 |        34.91 |       0.2  |       0.88 |      -0.35 |
| NAS100 |  20 |  15 | False  | False       |         1 |     3246 |           1.23 |       3.89 |     0.48 |       8.09 |        31.1  |       0.29 |       0.67 |      -0.37 |
| NAS100 |  20 |  30 | True   | False       |         1 |     2519 |           1.72 |       4.22 |     0.54 |       8.57 |        25.49 |       0.24 |       0.85 |      -0.04 |
| NAS100 |  20 |  30 | False  | False       |         1 |     2457 |           1.67 |       4    |     0.5  |       8.93 |        23.94 |       0.35 |       0.65 |      -0.07 |
| NAS100 |  20 |  60 | True   | False       |         1 |     1830 |           2.12 |       3.83 |     0.51 |       6.06 |        32.12 |       0.44 |       0.59 |      -0.88 |
| NAS100 |  20 |  60 | False  | False       |         1 |     1826 |           2.09 |       3.77 |     0.49 |       6.8  |        29.45 |       0.46 |       0.52 |      -0.79 |
| NAS100 |  14 |  30 | True   | True        |         1 |     1334 |           2.61 |       3.37 |     0.7  |       5.31 |        17.35 |       0.43 |       0.97 |      -0.73 |
| NAS100 |  14 |  30 | True   | False       |         2 |     2566 |           0.01 |       0.92 |     0.15 |       0.7  |        48.56 |      -0.4  |       0.73 |      -0.49 |
| NAS100 |  14 |  30 | True   | False       |         0 |     2566 |           3.44 |       7.82 |     0.96 |      16.39 |        18.24 |       0.79 |       1.13 |      -0.2  |
| US500  |  10 |  15 | True   | False       |         1 |     3627 |          -0.37 |      -0.84 |    -0.09 |      -0.74 |        47.02 |      -0.55 |       0.4  |      -1.34 |
| US500  |  10 |  15 | False  | False       |         1 |     3523 |          -0.59 |      -1.51 |    -0.19 |      -1.84 |        48.95 |      -0.59 |       0.26 |      -1.3  |
| US500  |  10 |  30 | True   | False       |         1 |     2692 |          -0.1  |       0.12 |     0.05 |       1.85 |        38.98 |      -0.28 |       0.44 |      -0.84 |
| US500  |  10 |  30 | False  | False       |         1 |     2627 |          -0.43 |      -0.65 |    -0.06 |       0.64 |        39.93 |      -0.35 |       0.26 |      -0.76 |
| US500  |  10 |  60 | True   | False       |         1 |     1920 |           0.18 |       0.69 |     0.14 |       3.19 |        31.13 |      -0.25 |       0.62 |      -1.05 |
| US500  |  10 |  60 | False  | False       |         1 |     1903 |           0.16 |       0.65 |     0.13 |       3.48 |        27.89 |      -0.21 |       0.54 |      -0.9  |
| US500  |  14 |  15 | True   | False       |         1 |     3557 |          -0.39 |      -0.91 |    -0.1  |      -0.19 |        42.42 |      -0.49 |       0.33 |      -1.32 |
| US500  |  14 |  15 | False  | False       |         1 |     3454 |          -0.62 |      -1.56 |    -0.19 |      -1.13 |        44.15 |      -0.55 |       0.2  |      -1.21 |
| US500  |  14 |  30 | True   | False       |         1 |     2600 |           0.18 |       0.76 |     0.15 |       3.4  |        35.65 |      -0.24 |       0.59 |      -0.73 |
| US500  |  14 |  30 | False  | False       |         1 |     2551 |          -0.16 |      -0.04 |     0.03 |       2.17 |        37.93 |      -0.31 |       0.41 |      -0.66 |
| US500  |  14 |  60 | True   | False       |         1 |     1898 |           0.24 |       0.77 |     0.15 |       3.14 |        31.26 |      -0.18 |       0.56 |      -1.13 |
| US500  |  14 |  60 | False  | False       |         1 |     1882 |           0.07 |       0.47 |     0.1  |       3.05 |        27.84 |      -0.17 |       0.43 |      -0.9  |
| US500  |  20 |  15 | True   | False       |         1 |     3378 |           0.14 |       0.76 |     0.15 |       3.32 |        34.7  |      -0.12 |       0.44 |      -1.16 |
| US500  |  20 |  15 | False  | False       |         1 |     3279 |          -0.12 |      -0.02 |     0.03 |       1.99 |        35.31 |      -0.22 |       0.3  |      -1.06 |
| US500  |  20 |  30 | True   | False       |         1 |     2485 |           0.95 |       2.5  |     0.41 |       7.05 |        26.27 |       0.18 |       0.67 |      -0.53 |
| US500  |  20 |  30 | False  | False       |         1 |     2440 |           0.6  |       1.66 |     0.28 |       5.48 |        25.34 |       0.13 |       0.44 |      -0.48 |
| US500  |  20 |  60 | True   | False       |         1 |     1813 |           0.85 |       1.75 |     0.3  |       4.58 |        30.2  |       0.06 |       0.59 |      -1.08 |
| US500  |  20 |  60 | False  | False       |         1 |     1797 |           0.49 |       1.15 |     0.21 |       3.92 |        26.33 |       0.01 |       0.44 |      -0.83 |
| US500  |  14 |  30 | True   | True        |         1 |     1337 |           0.96 |       1.39 |     0.39 |       3.68 |        18.21 |       0.07 |       0.71 |      -0.93 |
| US500  |  14 |  30 | True   | False       |         2 |     2600 |          -1.34 |      -2.22 |    -0.3  |      -4.51 |        54.88 |      -0.81 |       0.28 |      -0.98 |
| US500  |  14 |  30 | True   | False       |         0 |     2600 |           1.7  |       3.82 |     0.61 |      11.96 |        24.56 |       0.35 |       0.9  |      -0.47 |
| XAUUSD |  10 |  15 | True   | False       |         1 |     3255 |          -1.93 |      -4.95 |    -0.91 |     -10.4  |        71.74 |      -1.2  |      -0.68 |      -0.69 |
| XAUUSD |  10 |  15 | False  | False       |         1 |     3054 |          -1.87 |      -4.44 |    -0.78 |      -9.61 |        69.64 |      -0.96 |      -0.65 |      -0.43 |
| XAUUSD |  10 |  30 | True   | False       |         1 |     2397 |          -1.4  |      -2.48 |    -0.45 |      -5.19 |        48.43 |      -0.79 |      -0.17 |      -0.3  |
| XAUUSD |  10 |  30 | False  | False       |         1 |     2292 |          -1.34 |      -2.21 |    -0.38 |      -4.99 |        50.4  |      -0.57 |      -0.22 |      -0.06 |
| XAUUSD |  10 |  60 | True   | False       |         1 |     1682 |          -1.66 |      -1.97 |    -0.4  |      -4.37 |        41.05 |      -0.62 |      -0.22 |      -0.37 |
| XAUUSD |  10 |  60 | False  | False       |         1 |     1670 |          -1.89 |      -2.26 |    -0.44 |      -5.23 |        46.26 |      -0.6  |      -0.33 |      -0.35 |
| XAUUSD |  14 |  15 | True   | False       |         1 |     3190 |          -1.88 |      -4.73 |    -0.88 |     -10.05 |        70.65 |      -1.16 |      -0.66 |      -0.85 |
| XAUUSD |  14 |  15 | False  | False       |         1 |     3000 |          -1.9  |      -4.46 |    -0.8  |      -9.74 |        69.74 |      -0.95 |      -0.67 |      -0.71 |
| XAUUSD |  14 |  30 | True   | False       |         1 |     2380 |          -1.54 |      -2.76 |    -0.51 |      -5.58 |        53.46 |      -0.9  |      -0.17 |      -0.44 |
| XAUUSD |  14 |  30 | False  | False       |         1 |     2281 |          -1.54 |      -2.6  |    -0.46 |      -5.56 |        52.98 |      -0.69 |      -0.25 |      -0.24 |
| XAUUSD |  14 |  60 | True   | False       |         1 |     1647 |          -1.8  |      -2.14 |    -0.43 |      -4.47 |        45.78 |      -0.66 |      -0.25 |      -0.53 |
| XAUUSD |  14 |  60 | False  | False       |         1 |     1631 |          -1.98 |      -2.34 |    -0.45 |      -4.92 |        46.78 |      -0.58 |      -0.36 |      -0.55 |
| XAUUSD |  20 |  15 | True   | False       |         1 |     3159 |          -2.1  |      -5.26 |    -0.99 |     -10.43 |        71.95 |      -1.23 |      -0.8  |      -1.01 |
| XAUUSD |  20 |  15 | False  | False       |         1 |     2985 |          -2.1  |      -4.93 |    -0.89 |      -9.68 |        69.37 |      -0.99 |      -0.81 |      -0.91 |
| XAUUSD |  20 |  30 | True   | False       |         1 |     2345 |          -1.75 |      -3.15 |    -0.6  |      -6.16 |        54.29 |      -0.94 |      -0.3  |      -0.53 |
| XAUUSD |  20 |  30 | False  | False       |         1 |     2261 |          -1.75 |      -2.99 |    -0.54 |      -5.98 |        54.18 |      -0.74 |      -0.36 |      -0.37 |
| XAUUSD |  20 |  60 | True   | False       |         1 |     1620 |          -1.97 |      -2.33 |    -0.48 |      -4.46 |        45.06 |      -0.57 |      -0.41 |      -0.76 |
| XAUUSD |  20 |  60 | False  | False       |         1 |     1602 |          -2.05 |      -2.38 |    -0.47 |      -4.53 |        44.78 |      -0.49 |      -0.46 |      -0.76 |
| XAUUSD |  14 |  30 | True   | True        |         1 |     1266 |          -0.97 |      -0.84 |    -0.23 |      -2.99 |        39.89 |      -0.7  |       0.21 |       0.02 |
| XAUUSD |  14 |  30 | True   | False       |         2 |     2380 |          -3.31 |      -5.78 |    -1.1  |     -13.22 |        80.34 |      -1.71 |      -0.57 |      -0.64 |
| XAUUSD |  14 |  30 | True   | False       |         0 |     2380 |           0.23 |       0.35 |     0.09 |       2.73 |        18.82 |      -0.06 |       0.22 |      -0.24 |

**Summary across the 18 standard variants** (spread ×1, both directions):

| Symbol | Sharpe 2015–26 (mean / min / max) | Positive in both 2015–20 and 2021–26 | Sharpe 2025–26 (mean / min / max) |
|---|---|---|---|
| NAS100 | 0.50 / 0.34 / 0.58 | 15 of 18 | **−0.50 / −0.98 / −0.04** |
| US500 | 0.08 / −0.19 / 0.41 | 4 of 18 | −0.96 / −1.34 / −0.48 |
| XAUUSD | −0.60 / −0.99 / −0.38 | 0 of 18 | −0.55 / −1.01 / −0.06 |

**NAS100 by year** (base config: L 14, F 30, VWAP; 1x return %): 2015 −0.5, 2016 −4.0, 2017 −6.0, 2018 +13.9, 2019 +1.3, 2020 +3.6, 2021 +9.1, 2022 +26.0, 2023 −0.5\*, 2024 +16.2, 2025 −5.0, 2026 −0.5.

\*HistData has a gap in the regular-hours data from about April to July 2023, so 2023 has only about 140 days.

**Prop simulation.** Vol-targeted base config × scale. Rules: +10% target, −10% maximum loss, −5% daily loss. One start every trading day (`r3_noise_area_prop.csv`):

| symbol   |   scale | max_days   |   pass_pct |   median_days_to_pass |   starts |
|:---------|--------:|:-----------|-----------:|----------------------:|---------:|
| NAS100   |     0.5 | none       |       86.2 |                   294 |     2297 |
| NAS100   |     0.5 | 30         |        0   |                   nan |     2802 |
| NAS100   |     1   | none       |       71.1 |                   101 |     2598 |
| NAS100   |     1   | 30         |        4.6 |                    23 |     2802 |
| NAS100   |     2   | none       |       51.3 |                    34 |     2802 |
| NAS100   |     2   | 30         |       23.2 |                    17 |     2802 |
| US500    |     0.5 | none       |       71.5 |                   328 |     2523 |
| US500    |     0.5 | 30         |        0   |                   nan |     2777 |
| US500    |     1   | none       |       59.1 |                   135 |     2672 |
| US500    |     1   | 30         |        3.1 |                    20 |     2777 |
| US500    |     2   | none       |       44.5 |                    34 |     2769 |
| US500    |     2   | 30         |       19.4 |                    15 |     2777 |
| XAUUSD   |     0.5 | none       |       18.7 |                   666 |     1638 |
| XAUUSD   |     0.5 | 30         |        0   |                   nan |     2831 |
| XAUUSD   |     1   | none       |       31.4 |                   290 |     2739 |
| XAUUSD   |     1   | 30         |        0.5 |                    24 |     2831 |
| XAUUSD   |     2   | none       |       33.3 |                    47 |     2825 |
| XAUUSD   |     2   | 30         |       10.6 |                    18 |     2831 |

Pass rates at 30 days are low: 5% at 1x and 23% at 2x for NAS100. XAUUSD reaches 11% at 2x even though it **loses money**. So fast passes come mostly from variance, not edge.

## 4. How many variations were tried

| Item | Count |
|---|---|
| Candidate A grid (2025–26) | 144 |
| Candidate A long out-of-sample, fixed settings | 16 |
| Candidate A gross check | 16 |
| Candidate B grid | 63 |
| **Total strategy variants** | **239** |
| Random controls (benchmarks, not variants) | 400 |

Rounds 1 and 2 add roughly 900 more, mostly the 640 FX-fix cells. With that many tries, a single good-looking cell means nothing without an out-of-sample hold.

## 5. What to build next

**Build noise-area momentum for NAS100 / MNQ, NY session only, as a demo / forward-test EA. Do not take it to a paid challenge yet.**

Why this one:

1. It is the only idea with independent after-cost evidence: ripbacktest on NQ, and Baltussen across 60+ futures.
2. In our test it is robust to parameters: all 18 variants are positive over 2015–26.
3. It fits an EA naturally: a few decisions a day, a hard flat by the close, no overnight risk, and simple rules.

Why to be cautious:

- **It is negative in 2025–26 in all 18 variants**, and the independent out-of-sample study shows the same decay after publication.
- The net edge on a CFD is only 1–2 bp a trade. It is cost-critical.

Suggested EA settings:

- L 14, F 30, VWAP on (real volume if it runs on futures).
- Vol-targeted sizing, capped at 2–4x.
- Prefer MNQ on a futures prop account over a NAS100 CFD: lower all-in cost.

**Kill rule:** after 3 months forward, stop unless net expectancy is above about 1.5 bp a trade on at least 150 trades.

**Still not supported by evidence:** SweepRB in any direction, sweep continuation, gold or FX session effects, and BTC intraday.

## Data caveats

- **HistData.** Bid-only CFD data with no volume, so the VWAP is a TWAP proxy. There is a regular-hours gap from April to July 2023, and SPXUSD 2017 may be partial.
- **Spreads.** Constant in price units, so they are too harsh in early years. Gross columns are provided.
- **BTC.** Binance spot is a proxy for a BTC CFD.
- **Regime.** 2025–26 was a strong trend regime, with the gold rally especially.

## Files

- **Scripts:** `r3_sweep_continuation.py`, `r3_long_check.py`, `r3_long_gross.py`, `r3_noise_area.py`. Also changed: `data.py` (the `*_LONG` loaders), `sweeprb.py` (`*_LONG` specs) and `fetch_data.sh` (long index and gold years, BTC 2021–24).
- **Results** (`results/`):
  - `r3_sweep_continuation.csv`, `r3_long_check.csv`, `r3_long_check_yearly.csv`, `r3_long_gross.csv`, `r3_long_random_control.csv`
  - `r3_noise_area.csv`, `r3_noise_area_yearly.csv`, `r3_noise_area_prop.csv`, `r3_noise_area_equity.svg`
