# Round 4: popular trading educators' strategies, tested one by one (29 Nov 2026)

**Bottom line.** I coded 20 strategies from 16 well-known educators and ran each on 7 markets (140 tests), 2015–2026, after costs. **The ICT / smart-money / opening-range day-trading models lost money on 75 of their 77 tests; the other two are BTC results of +0.01R and +0.02R, which is noise.** Most lost 0.1–0.3R per trade, roughly what the spread costs. The matched random entries lost about as much, so the setups add little or nothing over a coin flip with the same stop and target. Only one test meets every bar I set: **Larry Connors' RSI(2) on US500**. Even that one is small (+0.10R a trade, 147 trades in 12 years) and doesn't survive a correction for testing 140 things at once. Qullamaggie's breakout looks great on BTC and the US indices (+0.8 to +2.0R a trade). But there are only 49–75 trades, and buying at random days in the same markets with the same stop and exits does almost as well. Most of that result is the bull market, not the setup.

One trap I caught on the way. The first run showed "Casper SMC" beating random on all 7 markets at +0.06 to +0.20R. The same code also made +0.19R on a **pure random walk**, which is impossible for a real edge. The cause was a look-ahead leak in my loop: whether a later setup got scanned depended on how an earlier setup played out *after* the later trade's entry. After the fix it is −0.03 to +0.02R. The audit scripts for this are in `traders/` (see "How the code was checked"). If a backtest of an SMC/ICT model shows a smooth equity curve, suspect this kind of bug first.

## What was tested and how

* **Data:** 1-minute bid bars converted to New York time (DST-aware).
  * HistData 2015-01 to 2026-11 for EURUSD, GBPUSD, USDJPY, XAUUSD, NAS100 (NSXUSD) and US500 (SPXUSD), with a gap around Apr–Jul 2023 and no volume.
  * Binance BTCUSDT spot, **now extended back to 2017-08** (the files sit in `data/binance/older/`, and the download loop is in the appendix), through 2026-10.
* **Costs:** one constant all-in spread (raw spread + commission).
  * EURUSD 1.2 pips, GBPUSD 1.5, USDJPY 1.2, gold $0.30, NAS100 1.5 pts, US500 0.5 pts, BTC 2 bp of price.
  * Buys fill at ask (bid + spread) and sells at bid.
* **Fills (conservative):**
  * A 1-minute bar that touches both stop and target counts as a **stop**.
  * A pending order's fill bar can only stop out.
  * A limit order is cancelled if price reaches the target first, or the stop before fill.
  * A gap through a stop at a bar's open fills at the open.
  * Stops otherwise fill exactly at the stop price, with no slippage. That is optimistic for tight-stop scalps (see caveats).
  * There is one position at a time per strategy and market. Trades whose risk is under 1.5 spreads are skipped.
* **Sizing:** 1% of equity risked per trade, compounding from $10k. All results are in R, the profit or loss divided by the entry-to-stop distance.
* **Splits:** the 2015–2020 half vs the 2021–2026 half (the out-of-sample half; BTC's first half starts 2017-08), plus 2025–26 on its own.
* **Two random benchmarks, 200 runs each:**
  * Every real trade is replaced by a market entry at the **same time of day on a random day within ±60 days**.
  * The stop is the same distance as a % of price, the target is the same number of R, and the partial/break-even rules and maximum holding time are the same.
  * "dir" uses a random direction. "side" keeps the strategy's direction, which tests timing only and controls for long-only strategies riding a bull market.
  * The p-value is the share of random runs with an average R at least as good as the strategy's.
* **PASS** means all of these:
  * at least 100 trades;
  * average R above 0 overall and in both halves;
  * beats both random benchmarks overall (p < 0.05);
  * beats random-direction in the 2021–26 half (p < 0.05).
* **"Survives Bonferroni"** means |z| > 3.66 against both benchmarks, the bar for 140 tests at 5%. Nothing qualifies.
* **Defaults, no tuning:** each educator's stated defaults were used. Where they are vague I made one interpretation, written down below, and did not try alternatives.

**Variant count (be suspicious of anything that looks good):**
* 140 scored tests (20 strategies × 7 markets).
* Plus 27 stress-test variants (9 pairs × cost 2×, 5-minute delay, flip).
* Plus 2 zero-cost diagnostics.
* Two earlier full runs were thrown away:
  * one had the Casper/Mentfx/Ali Khan look-ahead leak described above;
  * one used a too-strict reading of Raschke's "ADX rising" rule, which gave 7 trades in 12 years. It now reads "ADX > 30 and rose above 30 within the last 10 bars".

## Roster, rule specs and sources

"Native" means the markets the educator says they trade. Everything else is out-of-domain. Parts marked **[D]** are discretionary in the original and had to be turned into fixed rules; parts marked **[I]** are my interpretation.

| # | Educator | Strategy as coded | Native markets |
|---|---|---|---|
| 1 | ICT (Michael Huddleston) | Silver Bullet | NQ/ES, EURUSD, GBPUSD |
| 2 | ICT | 2022 Mentorship model | NQ/ES, FX |
| 3 | ICT | Judas swing (London) | FX, indices |
| 4 | TJR (TJR Trades) | sweep → 5m BOS → FVG retrace | NQ/ES |
| 5 | Powell Trades (Dumb Money Concepts) | 10 AM model | NQ |
| 6 | Andrew Aziz (with Zarattini) | 5-minute opening-range breakout | US stocks/QQQ (indices used as proxy) |
| 7 | JDun (JDun Trades) | 15-minute ORB break → retest | NQ |
| 8 | Umar Ashraf | opening-range break + VWAP hold | US stocks (indices used as proxy) |
| 9 | Casper SMC | order block + reclaim confirmation | FX, gold, indices |
| 10 | Mentfx | ICI (impulse-correction-impulse) | FX, gold, indices |
| 11 | Waqar Asim | London/NY one-hour scalp, 5-pip stop | EURUSD, GBPUSD |
| 12 | Tori Trades | 4H trendline break | FX, gold, index futures |
| 13 | Qullamaggie (Kristjan Kullamägi) | daily breakout (long only) | US momentum stocks (indices/BTC used as proxy) |
| 14 | Linda Raschke | Turtle Soup | futures (all) |
| 15 | Linda Raschke | Holy Grail | futures (all) |
| 16 | Larry Williams | volatility breakout | S&P / index futures |
| 17 | Larry Williams | Oops! | S&P / index futures |
| 18 | Larry Connors | RSI(2) | S&P 500 |
| 19 | Rayner Teo | 200/50 MA pullback | all |
| 20 | Ali Khan | Dealing Range Theory (DRT) | NQ/ES, EURUSD/GBPUSD |

**Skipped (no codable rules or no data):**
* **Kimchii** is the alias of Clayton Kim (@kimchi1x), a Solana memecoin scalper. He has never published a strategy ("he makes no videos and explains no strategy"), and memecoin on-chain data isn't something this stack has. Sources: [CrossMeme](https://crossmeme.app/guides/who-is-kimchi), [Bitcoin Foundation](https://bitcoinfoundation.org/news/people-in-crypto/who-is-kimchi-trader/).
* **Ross Cameron** trades small-cap US stocks only (gap-and-go / micro-pullbacks on low-float names) and needs Level 2 and tape reading. It isn't testable without a small-cap tick dataset.
* **Trader Nick** has an ambiguous identity. "Trader Nick" on [Trading Nut](https://tradingnut.com/trader-nick/) is a discretionary macro trader. [@NickDoesFutures](https://twittertraders.com/trader/nickdoesfutures) teaches a generic ICT sweep/FVG model already covered by rows 1–4.

### Rule specs (as coded; all times New York)

1. **ICT Silver Bullet**: [ICT 2023 mentorship, Silver Bullet lesson](https://edgeofict.com/learn/mentorship-2023/29-silver-bullet-time-based-trading-model-may-15), [summary](https://howtotrade.com/trading-strategies/ict-silver-bullet/)
   * Windows: 03–04, 10–11 and 14–15, on a 5m chart **[I: ICT says 1–5m]**.
   * Setup: the first FVG formed inside a window whose middle candle closed beyond the last 5m swing (displacement/MSS).
   * Entry: a limit at the FVG's midpoint (consequent encroachment), valid until the window ends.
   * Stop: beyond the FVG's first candle.
   * Target: the nearest unswept 5m swing at least 1R away, else 2R **[I]**.
   * Time exit: 1 hour after the window.
   * Not coded: higher-timeframe draw-on-liquidity bias **[D]** and ICT's minimum handle rule.
2. **ICT 2022 model**: [2022 Mentorship ep. 2](https://www.youtube.com/watch?v=tmeCWULSTHc)
   * Killzones: London 02–05 and NY 08:30–11.
   * Setup: a sweep of the Asia high/low, the previous day's high/low, or (in NY) the London high/low, first touch in the killzone. Then, within 12 bars, a 5m close through the last swing (MSS), with an FVG in that leg.
   * Entry: a limit at the FVG's near edge.
   * Stop: the sweep extreme.
   * Target: the nearest opposite session/day level at least 1R away, else 2R.
   * Time exit: 16:00.
   * Not coded: weekly/daily bias **[D]**.
3. **ICT Judas swing**: [summary of ICT's notes](https://michaeljhuddleston.org/notes/ict-judas-swing-strategy-how-to-trade-false-moves-for-maximum-profit/), [model](https://freedomtradingschool.com/en/ict-strategies/power-of-three-setup)
   * Window: 00:00–05:00.
   * Setup: price takes the Asia high (19:00–24:00) without taking the low, then a 5m close below the midnight open → short at market. Mirror for longs.
   * Stop: the extreme since midnight.
   * Target: the other side of the Asia range if at least 1R away, else 2R.
   * Time exit: 12:00.
   * Not coded: daily bias, and the FVG entry refinement **[D]**.
4. **TJR**: rules with timestamps to his own video in [Telonics' write-up](https://telonicstrading.com/research-tjr.html), [TJR on liquidity sweeps](https://www.youtube.com/watch?v=_Fkofoggjv4)
   * Sweep: of the Asia, London (02–05) or previous-day high/low between 09:30 and 09:50.
   * Confirmation: a 5m close through the last swing (BOS).
   * Entry: a limit at the near edge of the last FVG in the reversal leg, or at 50% of the leg (equilibrium) if there is none. No new entries after 10:30.
   * Stop: the sweep extreme **[I: "beyond the 2nd swing"]**.
   * Management: take half at 1R and move to break-even. The rest targets the nearest opposite level at least 1.5R away, else 2R.
   * Time exit: 16:00.
   * Not coded: the ES/NQ SMT gate **[D, not testable on every market]**.
5. **Powell 10 AM model**: [his 10 AM guide (transcript)](https://prepublish.ai/youtube-transcript/ZUXMPV_4bVY), [profile](https://www.marketframework.com/traders/powell-trades), [Market Monarch's codified spec](https://www.marketmonarch.co/10am-quant-research)
   * Level: the 10:00 one-minute open.
   * Manipulation: the first side to move 0.025 × daily ATR away, with the opposite wick under 0.015 × ATR. These are ATR-scaled versions of Monarch's 5-pt / 3-pt NQ thresholds **[I]**.
   * Confirmation: two consecutive 1m closes plus a 5m close back through the level.
   * Entry: a limit at the 10:00 open.
   * Stop: the manipulation extreme ("stop beyond the wick").
   * Target: 5R (he says 4–6R).
   * Time limits: the order expires at 12:00, and the trade closes at 16:00.
   * Not coded: equal-highs/lows targets and the news filter **[D]**.
6. **Aziz 5m ORB**: [Zarattini & Aziz 2023 paper](https://concretumgroup.com/wp-content/uploads/2026/02/Can-Day-Trading-Really-Be-Profitable.pdf), [independent replication: net zero](https://kruegeralgorithms.com/en/research/opening-range-breakout-paper-replication)
   * Signal: the direction of the 09:30–09:35 candle.
   * Entry: at market at 09:35.
   * Stop: the other end of that candle.
   * Target: 10R.
   * Time exit: 16:00.
   * The paper traded QQQ/stocks-in-play; index CFDs are used here as the proxy.
7. **JDun 15m ORB**: [PropBreaker summary](https://propbreaker.michelerossiofficial.com/strategies/vpa-orb-jdun-trades), [his video](https://www.youtube.com/watch?v=dJQLuH5XzXM)
   * Range: the 09:30–09:45 high/low.
   * Setup: a 5m close beyond the range, then a retest bar that touches the level and closes back outside the range.
   * Entry: at market after the retest bar.
   * Stop: the retest bar's extreme.
   * Target: the overnight or previous-day high/low at least 1R away, else 2R.
   * Time limits: entries until 12:00, and the trade closes at 16:00.
   * Not coded: the volume filter (HistData has no volume).
8. **Umar Ashraf ORB + VWAP**: [interview](https://www.forex.in.rs/edge-building-habits/), [strategy breakdown transcript](https://youtube2text.diguardia.org/v/i-made-72k-trading-with-this-strategy-full-breakdown-aW2dOLUjNrw)
   * Range: the first 5m bar.
   * Entry: the first 5m close beyond the range *and* beyond VWAP before 10:30, at market. VWAP is approximated by the time-weighted average price (TWAP) because there is no volume **[I]**.
   * Stop: the other end of the range.
   * Target: 2R ("at least 2–3R room").
   * Time exit: 11:30.
   * Not coded: gap, premarket-volume and narrative filters **[D]**.
9. **Casper SMC**: [his free ICT course (transcript)](https://pickscribe.com/v/A43dpyckcQQ/), [order-block video](https://www.youtube.com/watch?v=N5gSB6Vs5EE)
   * Bias: 4H structure (the last close through a swing).
   * Order block: the last opposite candle before a 15m FVG in the bias direction.
   * Entry: wait for a tap of the order block, then enter on a 15m close back through it (confirmation), between 02:00 and 11:00.
   * Stop: beyond the order block or the low since the tap.
   * Target: the nearest unswept 15m swing at least 2R away, else 3R.
   * Time cap: 48h.
   * Not coded: the M1/M5 MSS or SMT confirmation **[D]**.
10. **Mentfx ICI**: [workbook](https://mentfx.com/workbook.pdf), [Context/Validation/Entry cheat sheet](https://mentfx.com/wp-content/uploads/2025/07/cheatsheet.pdf)
    * Timeframes: Entry 15m, Validation 1H, Context daily **[I: V = E×6 → 1.5H, rounded]**. Daily and 1H structure must agree.
    * Pattern: a 15m impulse (BOS), then a confirmed correction swing.
    * Entry: a **buy stop at the correction high**, valid for 8h.
    * Stop: under the correction low.
    * Target: 3R, with break-even at 1R.
11. **Waqar Asim**: [FX Replay spec](https://fxreplay.com/strategies/waqar-asims-forex-scalping-strategy), [his system video](https://www.youtube.com/watch?v=mF0quxRXACo)
    * Windows: 03–04 and 09–10 NY.
    * Location filter: longs only below the middle of the last 24 one-hour bars (discount), shorts only above it (premium).
    * Trigger: a 1m sweep of a 1m swing (inducement), then a 1m close through the opposite swing (MSB), entered at market.
    * Stop: **5 pips** (4.5 bp of price on non-FX).
    * Management: take 50% at 3R and move to break-even, the other 50% at 10R.
    * Not coded: supply/demand zone selection **[D]**.
12. **Tori Trades trendline break**: [FX Replay mechanical spec](https://fxreplay.com/strategies/tori-trades-trendlines-strategy), [her video](https://www.youtube.com/watch?v=zT2hSb9IEZw)
    * Lines: 4H lines through pivots (3-bar fractals) with at least 3 touches (tolerance 0.2 ATR), touches at least 6 bars apart, at least 3 weeks old, and no close through the line.
    * Entry: at market on the first 4H close through the line.
    * Stop: the 12-bar extreme **[I: stands in for the "safety line"]**.
    * Target: 2R. Time cap: 20 days.
    * Not coded: the multi-timeframe line hierarchy **[D]**.
13. **Qullamaggie breakout**: [his 3 timeless setups](https://qullamaggie.com/my-3-timeless-setups-that-have-made-me-tens-of-millions/), [breakout page](https://www.kristjankullamagi.com/setups/breakout/)
    * Setup: a prior move of at least 6 × ADR% off the low of 20–63 days earlier (the "30%+ move" scaled by volatility) **[I]**, a 10-day range of at most 3 ADR, and close > SMA10 > SMA20.
    * Entry: a buy stop at the 10-day high.
    * Stop: the low of the day so far, capped at 1 ADR.
    * Exit: the first daily close below SMA10.
    * Not coded: the 1/3 partial after 3–5 days, and relative strength and catalysts **[D]**.
14. **Raschke Turtle Soup**: [Street Smarts (Connors & Raschke 1995)](https://dl.fxf1.com/files/books/english/Street%20Smarts%20(Laurence%20Connors).pdf), [Traders.com](https://technical.traders.com/tradersonline/display.asp?art=2414)
    * Setup: today makes a new 20-day low, and the prior 20-day low is at least 4 sessions old.
    * Entry: buy when price trades back up through that prior low, the same day.
    * Stop: today's low.
    * Exit: at the open of day 4 **[I: she trails]**.
    * Mirror for highs. Not coded: the re-entry rule.
15. **Raschke Holy Grail**: same book
    * Setup: ADX(14) > 30 (having risen above 30 within 10 bars), and a pullback bar touches the 20 EMA. Direction comes from +DI vs −DI.
    * Entry: a buy stop above that bar's high the next day.
    * Stop: the pullback bar's low.
    * Target: the 20-day high. Time cap: 20 days.
16. **Larry Williams volatility breakout**: [rule summary + robot](https://antontrader.com/en/estrategia-ruptura-volatilidad-williams-robot-mt5/)
    * Entry: buy stop at the open + 0.5 × yesterday's range, or sell stop at the open − 0.5 × range; whichever triggers first.
    * Stop: one range.
    * Exit: the first profitable open. Time cap: 20 days.
17. **Larry Williams Oops!**: [Traders.com](https://technical.traders.com/tradersonline/display.asp?art=2471), [rules](https://ungeracademy.com/blog/larry-williams-oops-setup)
    * Setup: the cash session (09:30–16:00) opens beyond the prior session's low (or high).
    * Entry: when price trades back through that level.
    * Stop: the day's extreme.
    * Exit: at the 16:00 close.
18. **Connors RSI(2)**: Short Term Trading Strategies That Work (2008), [cost-included test](https://backtrex.com/en/backtests/connors-rsi-2-sp-500)
    * Long: close > SMA200 and RSI(2) < 10 → buy the next open.
    * Short (mirror): close < SMA200 and RSI(2) > 90.
    * Exit: the first close beyond SMA5.
    * Connors uses no stop. A 3 × ATR(10) disaster stop defines 1R and the position size **[I]**.
19. **Rayner Teo MA pullback**: [his course lesson](https://www.tradingwithrayner.com/course/a-moving-average-trading-strategy-that-actually-works/)
    * Setup: close > SMA200, and a daily bar that dips to the SMA50 and closes above it as a bullish candle → buy the next open. Mirror for shorts.
    * Stop: the 5-day low − 1 ATR.
    * Target: the 20-day high. Time cap: 30 days.
20. **Ali Khan DRT**: [his DRT video](https://www.youtube.com/watch?v=QB3YzF1pzeo), [FX Replay spec](https://fxreplay.com/strategies/ali-khan-dealing-range-theory)
    * Bias: daily structure.
    * Dealing range (1H): price raids an old swing high, then closes below the last swing low within 24 bars. That leg is the range.
    * Entry: short with a limit at the 75% level (premium).
    * Stop: the range high. Target: the range low (= 3R).
    * Time limits: the order is valid 48h, with a 72h cap after that.
    * Mirror for longs. Not coded: SMT and equal-highs/lows (type 2) detection **[D]**.

## Scorecard

Ranked by average R per trade after costs, over the whole sample. Net and max drawdown use 1% risk per trade, compounded from $10k. "Random (dir / side)" is the average R of the matched random benchmarks. The full 140-row table is in `results/traders/SCORECARD_ALL.md` and `scorecard_all.csv`.

### Top 25 of 140

| # | Strategy | Market | Native | Trades | Win % | Avg R | PF | Max DD | Net | Avg R 15–20 | Avg R 21–26 | Avg R 25–26 | Random (dir / side) | p vs random (dir / side) | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Qullamaggie breakout | BTCUSD | yes | 49 | 20 | 2.026 | 3.61 | 9% | 118% | 2.754 | 1.639 | 0.150 | 0.343 / 0.699 | 0.035 / 0.090 | positive, not better than random |
| 2 | Raschke Holy Grail | NAS100 | yes | 37 | 43 | 1.354 | 3.37 | 9% | 52% | -0.139 | 2.768 | 5.545 | -0.002 / 0.039 | 0.005 / 0.025 | positive overall, fails a half |
| 3 | Qullamaggie breakout | US500 |  | 75 | 27 | 0.813 | 2.11 | 11% | 69% | 0.968 | 0.663 | 0.037 | -0.047 / 0.331 | 0.035 / 0.124 | positive, not better than random |
| 4 | Qullamaggie breakout | NAS100 | yes | 61 | 30 | 0.792 | 2.16 | 8% | 55% | 0.872 | 0.704 | 1.337 | -0.029 / 0.475 | 0.050 / 0.214 | positive, not better than random |
| 5 | Qullamaggie breakout | USDJPY |  | 54 | 26 | 0.228 | 1.32 | 13% | 11% | -0.273 | 0.479 | -0.423 | 0.019 / 0.369 | 0.284 / 0.607 | positive overall, fails a half |
| 6 | Tori trendline break | BTCUSD |  | 77 | 44 | 0.200 | 1.39 | 9% | 16% | -0.067 | 0.434 | 0.569 | 0.013 / -0.153 | 0.129 / 0.005 | positive overall, fails a half |
| 7 | Ali Khan DRT | EURUSD | yes | 388 | 29 | 0.146 | 1.20 | 28% | 65% | -0.022 | 0.318 | 0.381 | -0.121 / -0.105 | 0.005 / 0.005 | positive overall, fails a half |
| 8 | Raschke Turtle Soup | EURUSD | yes | 172 | 7 | 0.123 | 1.13 | 53% | -2% | 1.016 | -0.834 | -1.000 | -0.244 / -0.318 | 0.114 / 0.065 | positive overall, fails a half |
| 9 | Connors RSI(2) | US500 | yes | 147 | 72 | 0.103 | 1.85 | 4% | 16% | 0.020 | 0.168 | 0.202 | -0.003 / 0.025 | 0.005 / 0.020 | PASS |
| 10 | Ali Khan DRT | US500 | yes | 376 | 27 | 0.098 | 1.13 | 31% | 36% | -0.110 | 0.280 | 0.542 | -0.095 / -0.061 | 0.030 / 0.065 | positive overall, fails a half |
| 11 | Ali Khan DRT | BTCUSD |  | 393 | 27 | 0.083 | 1.11 | 36% | 30% | 0.264 | -0.028 | -0.433 | -0.034 / 0.003 | 0.095 / 0.209 | positive overall, fails a half |
| 12 | L. Williams vol breakout | BTCUSD |  | 1531 | 65 | 0.071 | 1.21 | 17% | 174% | 0.099 | 0.054 | 0.010 | 0.031 / -0.006 | 0.244 / 0.070 | positive, not better than random |
| 13 | Raschke Holy Grail | BTCUSD |  | 68 | 41 | 0.064 | 1.11 | 12% | 4% | 0.481 | -0.110 | -0.039 | 0.022 / 0.149 | 0.408 / 0.652 | positive overall, fails a half |
| 14 | Tori trendline break | NAS100 | yes | 133 | 36 | 0.042 | 1.07 | 12% | 5% | -0.139 | 0.216 | -0.272 | -0.002 / -0.178 | 0.383 / 0.040 | positive overall, fails a half |
| 15 | Connors RSI(2) | NAS100 | yes | 132 | 67 | 0.040 | 1.24 | 4% | 5% | -0.031 | 0.094 | 0.060 | -0.009 / 0.031 | 0.164 / 0.408 | positive overall, fails a half |
| 16 | Qullamaggie breakout | GBPUSD |  | 31 | 23 | 0.036 | 1.05 | 11% | 0% | 0.632 | -0.292 | -0.322 | -0.088 / 0.166 | 0.318 / 0.617 | positive overall, fails a half |
| 17 | Rayner Teo MA pullback | USDJPY | yes | 77 | 62 | 0.034 | 1.10 | 8% | 2% | 0.113 | -0.065 | -0.183 | -0.007 / 0.040 | 0.363 / 0.542 | positive overall, fails a half |
| 18 | Tori trendline break | XAUUSD | yes | 151 | 39 | 0.031 | 1.05 | 17% | 3% | 0.047 | 0.015 | 0.101 | 0.020 / -0.128 | 0.418 / 0.080 | positive, not better than random |
| 19 | L. Williams Oops | US500 | yes | 651 | 34 | 0.021 | 1.04 | 34% | 0% | 0.069 | -0.028 | 0.093 | -0.029 / -0.041 | 0.239 / 0.199 | positive overall, fails a half |
| 20 | L. Williams vol breakout | USDJPY |  | 1715 | 58 | 0.018 | 1.05 | 44% | 20% | 0.056 | -0.021 | 0.001 | -0.027 / -0.027 | 0.229 / 0.264 | positive overall, fails a half |
| 21 | Connors RSI(2) | BTCUSD |  | 144 | 69 | 0.017 | 1.11 | 3% | 2% | 0.009 | 0.020 | 0.012 | 0.002 / 0.019 | 0.378 / 0.512 | positive, not better than random |
| 22 | Casper SMC OB | BTCUSD |  | 3910 | 28 | 0.017 | 1.02 | 77% | 9% | 0.079 | -0.015 | 0.037 | -0.051 / -0.040 | 0.025 / 0.035 | positive overall, fails a half |
| 23 | Ali Khan DRT | GBPUSD | yes | 428 | 25 | 0.016 | 1.02 | 27% | 1% | 0.074 | -0.044 | -0.308 | -0.118 / -0.101 | 0.065 / 0.080 | positive overall, fails a half |
| 24 | L. Williams vol breakout | NAS100 | yes | 1751 | 58 | 0.013 | 1.03 | 41% | 9% | 0.004 | 0.022 | 0.070 | -0.013 / -0.029 | 0.308 / 0.239 | positive, not better than random |
| 25 | ICT Judas Swing | BTCUSD |  | 1261 | 35 | 0.010 | 1.02 | 43% | -6% | 0.031 | -0.002 | -0.137 | -0.036 / -0.043 | 0.184 / 0.109 | positive overall, fails a half |

### Every strategy on its native markets

| # | Strategy | Market | Native | Trades | Win % | Avg R | PF | Max DD | Net | Avg R 15–20 | Avg R 21–26 | Avg R 25–26 | Random (dir / side) | p vs random (dir / side) | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Qullamaggie breakout | BTCUSD | yes | 49 | 20 | 2.026 | 3.61 | 9% | 118% | 2.754 | 1.639 | 0.150 | 0.343 / 0.699 | 0.035 / 0.090 | positive, not better than random |
| 2 | Raschke Holy Grail | NAS100 | yes | 37 | 43 | 1.354 | 3.37 | 9% | 52% | -0.139 | 2.768 | 5.545 | -0.002 / 0.039 | 0.005 / 0.025 | positive overall, fails a half |
| 3 | Qullamaggie breakout | NAS100 | yes | 61 | 30 | 0.792 | 2.16 | 8% | 55% | 0.872 | 0.704 | 1.337 | -0.029 / 0.475 | 0.050 / 0.214 | positive, not better than random |
| 4 | Ali Khan DRT | EURUSD | yes | 388 | 29 | 0.146 | 1.20 | 28% | 65% | -0.022 | 0.318 | 0.381 | -0.121 / -0.105 | 0.005 / 0.005 | positive overall, fails a half |
| 5 | Raschke Turtle Soup | EURUSD | yes | 172 | 7 | 0.123 | 1.13 | 53% | -2% | 1.016 | -0.834 | -1.000 | -0.244 / -0.318 | 0.114 / 0.065 | positive overall, fails a half |
| 6 | Connors RSI(2) | US500 | yes | 147 | 72 | 0.103 | 1.85 | 4% | 16% | 0.020 | 0.168 | 0.202 | -0.003 / 0.025 | 0.005 / 0.020 | PASS |
| 7 | Ali Khan DRT | US500 | yes | 376 | 27 | 0.098 | 1.13 | 31% | 36% | -0.110 | 0.280 | 0.542 | -0.095 / -0.061 | 0.030 / 0.065 | positive overall, fails a half |
| 8 | Tori trendline break | NAS100 | yes | 133 | 36 | 0.042 | 1.07 | 12% | 5% | -0.139 | 0.216 | -0.272 | -0.002 / -0.178 | 0.383 / 0.040 | positive overall, fails a half |
| 9 | Connors RSI(2) | NAS100 | yes | 132 | 67 | 0.040 | 1.24 | 4% | 5% | -0.031 | 0.094 | 0.060 | -0.009 / 0.031 | 0.164 / 0.408 | positive overall, fails a half |
| 10 | Rayner Teo MA pullback | USDJPY | yes | 77 | 62 | 0.034 | 1.10 | 8% | 2% | 0.113 | -0.065 | -0.183 | -0.007 / 0.040 | 0.363 / 0.542 | positive overall, fails a half |
| 11 | Tori trendline break | XAUUSD | yes | 151 | 39 | 0.031 | 1.05 | 17% | 3% | 0.047 | 0.015 | 0.101 | 0.020 / -0.128 | 0.418 / 0.080 | positive, not better than random |
| 12 | L. Williams Oops | US500 | yes | 651 | 34 | 0.021 | 1.04 | 34% | 0% | 0.069 | -0.028 | 0.093 | -0.029 / -0.041 | 0.239 / 0.199 | positive overall, fails a half |
| 13 | Ali Khan DRT | GBPUSD | yes | 428 | 25 | 0.016 | 1.02 | 27% | 1% | 0.074 | -0.044 | -0.308 | -0.118 / -0.101 | 0.065 / 0.080 | positive overall, fails a half |
| 14 | L. Williams vol breakout | NAS100 | yes | 1751 | 58 | 0.013 | 1.03 | 41% | 9% | 0.004 | 0.022 | 0.070 | -0.013 / -0.029 | 0.308 / 0.239 | positive, not better than random |
| 15 | Rayner Teo MA pullback | NAS100 | yes | 70 | 69 | 0.006 | 1.02 | 9% | 0% | 0.259 | -0.195 | -0.018 | -0.000 / 0.076 | 0.493 / 0.776 | positive overall, fails a half |
| 16 | L. Williams vol breakout | US500 | yes | 1763 | 58 | 0.004 | 1.01 | 37% | -8% | 0.014 | -0.006 | 0.010 | -0.023 / -0.047 | 0.303 / 0.239 | positive overall, fails a half |
| 17 | Mentfx ICI | NAS100 | yes | 1534 | 18 | -0.016 | 0.97 | 53% | -33% | -0.052 | 0.024 | 0.010 | -0.066 / -0.012 | 0.114 / 0.552 | FAIL |
| 18 | Rayner Teo MA pullback | US500 | yes | 86 | 67 | -0.017 | 0.95 | 5% | -2% | -0.068 | 0.015 | -0.169 | 0.017 / 0.038 | 0.677 / 0.746 | FAIL |
| 19 | L. Williams Oops | NAS100 | yes | 684 | 32 | -0.020 | 0.96 | 47% | -22% | -0.155 | 0.126 | 0.163 | -0.033 / -0.056 | 0.413 / 0.299 | FAIL |
| 20 | Mentfx ICI | XAUUSD | yes | 1451 | 17 | -0.021 | 0.96 | 60% | -37% | -0.036 | -0.007 | 0.071 | -0.079 / -0.032 | 0.085 / 0.413 | FAIL |
| 21 | Casper SMC OB | XAUUSD | yes | 3667 | 28 | -0.028 | 0.96 | 89% | -78% | -0.075 | 0.024 | 0.100 | -0.104 / -0.089 | 0.005 / 0.010 | FAIL |
| 22 | Tori trendline break | GBPUSD | yes | 151 | 40 | -0.031 | 0.95 | 18% | -6% | 0.011 | -0.077 | -0.128 | -0.007 / -0.128 | 0.562 / 0.214 | FAIL |
| 23 | Tori trendline break | US500 | yes | 122 | 37 | -0.043 | 0.93 | 13% | -6% | -0.078 | -0.002 | -0.077 | -0.013 / -0.138 | 0.572 / 0.204 | FAIL |
| 24 | ICT Judas Swing | EURUSD | yes | 1805 | 32 | -0.084 | 0.87 | 84% | -82% | -0.081 | -0.086 | -0.109 | -0.161 / -0.164 | 0.015 / 0.010 | FAIL |
| 25 | Ali Khan DRT | NAS100 | yes | 407 | 23 | -0.091 | 0.88 | 48% | -35% | -0.187 | 0.017 | 0.259 | -0.088 / -0.055 | 0.498 / 0.677 | FAIL |
| 26 | Casper SMC OB | GBPUSD | yes | 3593 | 26 | -0.092 | 0.88 | 98% | -98% | -0.092 | -0.091 | -0.179 | -0.100 / -0.094 | 0.408 / 0.463 | FAIL |
| 27 | Raschke Turtle Soup | XAUUSD | yes | 178 | 11 | -0.099 | 0.89 | 42% | -29% | -0.414 | 0.183 | -0.717 | -0.059 / -0.180 | 0.423 / 0.343 | FAIL |
| 28 | Rayner Teo MA pullback | EURUSD | yes | 97 | 62 | -0.115 | 0.68 | 14% | -11% | -0.181 | -0.043 | 0.071 | 0.015 / 0.038 | 0.940 / 0.955 | FAIL |
| 29 | Umar ORB + VWAP | NAS100 | yes | 2782 | 36 | -0.117 | 0.80 | 97% | -97% | -0.171 | -0.060 | -0.055 | -0.102 / -0.104 | 0.731 / 0.697 | FAIL |
| 30 | Rayner Teo MA pullback | XAUUSD | yes | 81 | 62 | -0.119 | 0.67 | 12% | -9% | -0.147 | -0.092 | 0.164 | 0.000 / 0.114 | 0.896 / 1.000 | FAIL |
| 31 | Casper SMC OB | EURUSD | yes | 3682 | 25 | -0.121 | 0.84 | 100% | -99% | -0.112 | -0.130 | -0.141 | -0.107 / -0.092 | 0.677 / 0.831 | FAIL |
| 32 | Casper SMC OB | NAS100 | yes | 3826 | 25 | -0.125 | 0.84 | 100% | -100% | -0.225 | -0.022 | -0.173 | -0.100 / -0.083 | 0.776 / 0.891 | FAIL |
| 33 | ICT 2022 Model | EURUSD | yes | 938 | 22 | -0.138 | 0.82 | 78% | -77% | -0.068 | -0.206 | -0.330 | -0.194 / -0.201 | 0.139 / 0.154 | FAIL |
| 34 | Mentfx ICI | EURUSD | yes | 1464 | 14 | -0.138 | 0.75 | 90% | -88% | -0.103 | -0.171 | -0.242 | -0.101 / -0.067 | 0.806 / 0.965 | FAIL |
| 35 | Rayner Teo MA pullback | GBPUSD | yes | 91 | 58 | -0.143 | 0.63 | 12% | -12% | -0.122 | -0.162 | -0.422 | 0.008 / 0.081 | 0.940 / 0.985 | FAIL |
| 36 | Raschke Holy Grail | US500 | yes | 45 | 29 | -0.143 | 0.80 | 15% | -7% | -0.496 | 0.166 | 0.344 | 0.086 / 0.105 | 0.741 / 0.776 | FAIL |
| 37 | Umar ORB + VWAP | US500 | yes | 2750 | 35 | -0.149 | 0.76 | 99% | -99% | -0.197 | -0.098 | -0.089 | -0.121 / -0.121 | 0.856 / 0.856 | FAIL |
| 38 | Tori trendline break | EURUSD | yes | 141 | 32 | -0.152 | 0.77 | 25% | -20% | -0.182 | -0.121 | -0.511 | -0.028 / -0.112 | 0.886 / 0.632 | FAIL |
| 39 | Aziz 5m ORB | NAS100 | yes | 2713 | 16 | -0.154 | 0.82 | 99% | -99% | -0.235 | -0.083 | -0.080 | -0.092 / -0.091 | 0.881 / 0.896 | FAIL |
| 40 | ICT Judas Swing | US500 | yes | 1421 | 27 | -0.160 | 0.78 | 93% | -92% | -0.244 | -0.094 | -0.011 | -0.134 / -0.143 | 0.711 / 0.612 | FAIL |
| 41 | TJR sweep-BOS-FVG | US500 | yes | 966 | 40 | -0.161 | 0.74 | 82% | -81% | -0.175 | -0.149 | -0.155 | -0.153 / -0.164 | 0.577 / 0.463 | FAIL |
| 42 | TJR sweep-BOS-FVG | NAS100 | yes | 1021 | 42 | -0.166 | 0.72 | 85% | -83% | -0.253 | -0.087 | -0.010 | -0.131 / -0.142 | 0.801 / 0.746 | FAIL |
| 43 | Mentfx ICI | GBPUSD | yes | 1508 | 14 | -0.170 | 0.71 | 93% | -93% | -0.186 | -0.154 | -0.200 | -0.100 / -0.065 | 0.955 / 0.990 | FAIL |
| 44 | Aziz 5m ORB | US500 | yes | 2608 | 15 | -0.181 | 0.79 | 100% | -100% | -0.222 | -0.147 | -0.201 | -0.125 / -0.125 | 0.876 / 0.871 | FAIL |
| 45 | ICT Judas Swing | GBPUSD | yes | 1825 | 30 | -0.184 | 0.73 | 97% | -97% | -0.167 | -0.203 | -0.180 | -0.144 / -0.143 | 0.900 / 0.915 | FAIL |
| 46 | Powell 10AM model | NAS100 | yes | 1233 | 19 | -0.186 | 0.77 | 93% | -92% | -0.273 | -0.109 | 0.039 | -0.105 / -0.106 | 0.891 / 0.930 | FAIL |
| 47 | Rayner Teo MA pullback | BTCUSD | yes | 64 | 58 | -0.187 | 0.52 | 12% | -11% | -0.185 | -0.188 | -0.234 | 0.006 / -0.004 | 0.975 / 0.960 | FAIL |
| 48 | Waqar Asim scalp | EURUSD | yes | 5279 | 20 | -0.187 | 0.77 | 100% | -100% | -0.169 | -0.207 | -0.177 | -0.184 / -0.188 | 0.532 / 0.483 | FAIL |
| 49 | ICT Judas Swing | NAS100 | yes | 1377 | 28 | -0.190 | 0.75 | 95% | -95% | -0.296 | -0.098 | -0.052 | -0.113 / -0.124 | 0.945 / 0.900 | FAIL |
| 50 | ICT 2022 Model | NAS100 | yes | 775 | 19 | -0.196 | 0.76 | 82% | -81% | -0.312 | -0.101 | -0.155 | -0.138 / -0.148 | 0.736 / 0.721 | FAIL |
| 51 | ICT 2022 Model | GBPUSD | yes | 915 | 20 | -0.209 | 0.74 | 88% | -87% | -0.255 | -0.161 | -0.046 | -0.166 / -0.181 | 0.771 / 0.711 | FAIL |
| 52 | JDun 15m ORB retest | NAS100 | yes | 1159 | 21 | -0.209 | 0.73 | 94% | -93% | -0.384 | -0.063 | -0.043 | -0.152 / -0.149 | 0.836 / 0.816 | FAIL |
| 53 | Raschke Turtle Soup | US500 | yes | 163 | 7 | -0.210 | 0.77 | 52% | -36% | -0.064 | -0.334 | -0.974 | -0.106 / -0.209 | 0.522 / 0.403 | FAIL |
| 54 | Raschke Holy Grail | GBPUSD | yes | 50 | 38 | -0.217 | 0.65 | 11% | -11% | -0.168 | -0.260 | -0.405 | -0.022 / 0.258 | 0.791 / 0.985 | FAIL |
| 55 | Waqar Asim scalp | GBPUSD | yes | 5375 | 19 | -0.225 | 0.72 | 100% | -100% | -0.229 | -0.222 | -0.239 | -0.211 / -0.225 | 0.697 / 0.493 | FAIL |
| 56 | ICT Silver Bullet | NAS100 | yes | 3286 | 28 | -0.227 | 0.68 | 100% | -100% | -0.311 | -0.153 | -0.146 | -0.156 / -0.155 | 1.000 / 0.990 | FAIL |
| 57 | ICT Silver Bullet | US500 | yes | 3165 | 27 | -0.239 | 0.67 | 100% | -100% | -0.313 | -0.179 | -0.147 | -0.184 / -0.181 | 0.990 / 0.985 | FAIL |
| 58 | Raschke Holy Grail | XAUUSD | yes | 57 | 37 | -0.240 | 0.62 | 15% | -13% | -0.285 | -0.177 | 0.089 | -0.033 / 0.204 | 0.826 / 0.995 | FAIL |
| 59 | Raschke Holy Grail | USDJPY | yes | 46 | 35 | -0.243 | 0.68 | 17% | -11% | -0.069 | -0.489 | 0.018 | 0.095 / 0.180 | 0.851 / 0.935 | FAIL |
| 60 | ICT 2022 Model | US500 | yes | 831 | 18 | -0.247 | 0.70 | 90% | -89% | -0.332 | -0.177 | -0.219 | -0.164 / -0.172 | 0.891 / 0.841 | FAIL |
| 61 | ICT Silver Bullet | EURUSD | yes | 3557 | 27 | -0.259 | 0.64 | 100% | -100% | -0.198 | -0.324 | -0.368 | -0.245 / -0.253 | 0.751 / 0.582 | FAIL |
| 62 | ICT Silver Bullet | GBPUSD | yes | 3574 | 26 | -0.271 | 0.63 | 100% | -100% | -0.260 | -0.283 | -0.368 | -0.229 / -0.233 | 0.985 / 0.955 | FAIL |
| 63 | Raschke Turtle Soup | USDJPY | yes | 180 | 7 | -0.286 | 0.69 | 60% | -47% | -0.405 | -0.168 | -0.100 | -0.043 / -0.048 | 0.701 / 0.692 | FAIL |
| 64 | Raschke Holy Grail | EURUSD | yes | 46 | 22 | -0.468 | 0.40 | 21% | -20% | -0.429 | -0.510 | -0.496 | -0.022 / 0.209 | 0.970 / 1.000 | FAIL |
| 65 | Raschke Turtle Soup | NAS100 | yes | 181 | 6 | -0.550 | 0.42 | 67% | -65% | -0.607 | -0.499 | -0.193 | -0.121 / -0.249 | 0.876 / 0.836 | FAIL |
| 66 | Raschke Turtle Soup | GBPUSD | yes | 194 | 3 | -0.589 | 0.39 | 70% | -70% | -0.682 | -0.498 | -0.799 | -0.217 / -0.313 | 0.940 / 0.821 | FAIL |

### By strategy family (all 7 markets)

| Strategy | Markets with avg R > 0 (of 7) | Mean avg R, all 7 markets | Mean avg R 2021–26 | Total trades |
|---|---|---|---|---|
| Qullamaggie breakout | 5.0 | +0.497 | +0.412 | 337 |
| Ali Khan DRT | 4.0 | +0.029 | +0.082 | 2627 |
| Raschke Holy Grail | 2.0 | +0.015 | +0.198 | 349 |
| Connors RSI(2) | 3.0 | +0.010 | +0.034 | 988 |
| L. Williams vol breakout | 4.0 | +0.007 | +0.020 | 11799 |
| Tori trendline break | 3.0 | +0.000 | +0.066 | 920 |
| L. Williams Oops | 1.0 | -0.059 | -0.026 | 4634 |
| Mentfx ICI | 0.0 | -0.067 | -0.051 | 10681 |
| Casper SMC OB | 1.0 | -0.075 | -0.051 | 26097 |
| Rayner Teo MA pullback | 2.0 | -0.077 | -0.104 | 566 |
| Umar ORB + VWAP | 0.0 | -0.116 | -0.104 | 20230 |
| ICT Judas Swing | 1.0 | -0.136 | -0.130 | 10331 |
| Aziz 5m ORB | 0.0 | -0.172 | -0.150 | 19931 |
| ICT 2022 Model | 0.0 | -0.174 | -0.146 | 6135 |
| TJR sweep-BOS-FVG | 0.0 | -0.194 | -0.184 | 6934 |
| Powell 10AM model | 0.0 | -0.195 | -0.158 | 8625 |
| Raschke Turtle Soup | 1.0 | -0.232 | -0.269 | 1260 |
| ICT Silver Bullet | 0.0 | -0.240 | -0.228 | 24122 |
| Waqar Asim scalp | 0.0 | -0.245 | -0.203 | 36383 |
| JDun 15m ORB retest | 0.0 | -0.256 | -0.212 | 7947 |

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

| Strategy | Market | Test | Trades | Avg R | 2015–20 | 2021–26 |
|---|---|---|---|---|---|---|
| Connors RSI(2) | US500 | base | 147 | +0.103 | +0.020 | +0.168 |
| Connors RSI(2) | US500 | cost2x | 147 | +0.098 | +0.013 | +0.164 |
| Connors RSI(2) | US500 | delay5 | 147 | +0.096 | +0.003 | +0.167 |
| Connors RSI(2) | US500 | flip | 147 | -0.128 | -0.060 | -0.180 |
| Connors RSI(2) | NAS100 | base | 132 | +0.040 | -0.031 | +0.094 |
| Connors RSI(2) | NAS100 | cost2x | 132 | +0.036 | -0.037 | +0.092 |
| Connors RSI(2) | NAS100 | delay5 | 132 | +0.037 | -0.038 | +0.094 |
| Connors RSI(2) | NAS100 | flip | 132 | -0.076 | -0.058 | -0.089 |
| Ali Khan DRT | EURUSD | base | 388 | +0.146 | -0.022 | +0.318 |
| Ali Khan DRT | EURUSD | cost2x | 411 | +0.063 | -0.064 | +0.198 |
| Ali Khan DRT | EURUSD | delay5 | 417 | +0.134 | -0.040 | +0.309 |
| Ali Khan DRT | EURUSD | flip | 14 | -0.429 | -0.333 | -0.500 |
| Ali Khan DRT | US500 | base | 376 | +0.098 | -0.110 | +0.280 |
| Ali Khan DRT | US500 | cost2x | 373 | +0.031 | -0.210 | +0.229 |
| Ali Khan DRT | US500 | delay5 | 411 | +0.092 | -0.123 | +0.281 |
| Ali Khan DRT | US500 | flip | 12 | -0.561 | -1.000 | -0.342 |
| Qullamaggie breakout | US500 | base | 75 | +0.813 | +0.968 | +0.663 |
| Qullamaggie breakout | US500 | cost2x | 74 | +0.715 | +0.908 | +0.532 |
| Qullamaggie breakout | US500 | delay5 | 75 | +0.752 | +0.929 | +0.571 |
| Qullamaggie breakout | US500 | flip | 74 | -0.129 | +0.233 | -0.472 |
| Qullamaggie breakout | NAS100 | base | 61 | +0.792 | +0.872 | +0.704 |
| Qullamaggie breakout | NAS100 | cost2x | 59 | +0.792 | +0.895 | +0.686 |
| Qullamaggie breakout | NAS100 | delay5 | 61 | +0.789 | +0.889 | +0.679 |
| Qullamaggie breakout | NAS100 | flip | 58 | -0.512 | -0.611 | -0.413 |
| Qullamaggie breakout | BTCUSD | base | 49 | +2.026 | +2.754 | +1.639 |
| Qullamaggie breakout | BTCUSD | cost2x | 49 | +1.956 | +2.699 | +1.562 |
| Qullamaggie breakout | BTCUSD | delay5 | 49 | +1.976 | +2.511 | +1.692 |
| Qullamaggie breakout | BTCUSD | flip | 49 | -0.451 | -0.590 | -0.378 |
| Casper SMC OB | XAUUSD | base | 3667 | -0.028 | -0.075 | +0.024 |
| Casper SMC OB | XAUUSD | cost2x | 3636 | -0.135 | -0.205 | -0.061 |
| Casper SMC OB | XAUUSD | delay5 | 3591 | -0.028 | -0.058 | +0.004 |
| Casper SMC OB | XAUUSD | flip | 3707 | -0.127 | -0.126 | -0.129 |
| Casper SMC OB | BTCUSD | base | 3910 | +0.017 | +0.079 | -0.015 |
| Casper SMC OB | BTCUSD | cost2x | 3925 | -0.032 | +0.041 | -0.069 |
| Casper SMC OB | BTCUSD | delay5 | 3877 | +0.018 | +0.067 | -0.007 |
| Casper SMC OB | BTCUSD | flip | 3964 | -0.085 | -0.117 | -0.068 |

## How the code was checked

1. **Look-ahead, coarse:** every strategy was rebuilt on data cut off at two dates (`lookahead_check.py`). Every order before the cut is identical.
2. **Look-ahead, strict:** for 12 sampled orders per strategy, every bar from the order's activation onward was replaced with a different random continuation, and the strategy was rebuilt (`causal_check.py`). Order fields must not change.
   * This is the check that caught the leak in Casper, Mentfx and Ali Khan: a skip-ahead loop made one setup's selection depend on another setup's future.
   * After the fix, 0 of 12 orders change for every strategy.
3. **Engine bias:** every strategy was run with zero costs on synthetic random walks, where no edge can exist (`synthetic_check.py`). It was also checked against an independent tick-by-tick re-simulation.
   * With coarse ticks (6 price steps a minute), fixed stop fills look optimistic. Price jumps past the stop, but the fill is recorded at the stop, so tight-stop strategies get a fake +0.1R. With fine ticks (60/min) the bias mostly disappears.
   * Waqar's 5-pip scalp still shows about +0.09R of this bias. That means its real-data loss of −0.19 to −0.33R is probably *understated*.
   * Turtle Soup's results are dominated by a few huge winners (its stop at the day's low is tiny), so its averages are noisy in both directions.

| Strategy | coarse ticks (6/min) avg R | z | fine ticks (60/min) avg R | z |
|---|---|---|---|---|
| Ali Khan DRT | +0.175 | +1.1 | +0.030 | +0.1 |
| Aziz 5m ORB | +0.141 | +2.0 | -0.003 | -0.0 |
| Casper SMC OB | -0.023 | -0.7 | +0.058 | +1.2 |
| Connors RSI(2) | +0.002 | +0.0 | +0.032 | +1.0 |
| ICT 2022 Model | -0.038 | -0.5 | +0.084 | +0.7 |
| ICT Judas Swing | -0.038 | -0.7 | +0.008 | +0.0 |
| ICT Silver Bullet | -0.041 | -1.6 | -0.066 | -1.9 |
| JDun 15m ORB retest | +0.198 | +1.4 | -0.128 | -1.1 |
| L. Williams Oops | +0.104 | +0.5 | -0.141 | -1.8 |
| L. Williams vol breakout | +0.002 | +0.1 | -0.003 | -0.1 |
| Mentfx ICI | +0.007 | +0.2 | +0.030 | +0.5 |
| Powell 10AM model | -0.037 | -0.6 | -0.010 | -0.1 |
| Qullamaggie breakout | -0.210 | -0.6 | -0.068 | -0.2 |
| Raschke Holy Grail | -0.182 | -0.6 | +0.100 | -0.0 |
| Raschke Turtle Soup | -0.400 | -3.2 | -0.955 | -inf |
| Rayner Teo MA pullback | +0.045 | +0.4 | -0.104 | -0.6 |
| TJR sweep-BOS-FVG | -0.007 | -0.3 | -0.063 | -1.1 |
| Tori trendline break | -0.018 | -0.3 | -0.195 | -0.9 |
| Umar ORB + VWAP | +0.048 | +1.6 | -0.012 | -0.3 |
| Waqar Asim scalp | +0.134 | +3.8 | +0.090 | +1.8 |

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
