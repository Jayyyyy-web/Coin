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

