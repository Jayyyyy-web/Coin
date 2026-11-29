# SweepRB_EA – backtest results summary

**Bottom line: with the EA's default inputs, the strategy lost money on every symbol, in both presets, with and without break-even,
in both halves of the test period, and under every parameter / cost variation tried, except one (BTCUSD Asia with zero trading costs, which roughly broke even).**
This is a Python simulation on 1-minute data, not an MT5 tick test. But the losses are large and consistent, and switching the fill
assumptions from pessimistic to optimistic barely changes them, so a modelling quirk is unlikely to be the cause.

Start $10,000, 1% risk per trade, TP 2R. Data: EURUSD / XAUUSD / NAS100 2025-01-01 → 2026-11-13 (HistData M1);
BTCUSD 2025-01-01 → 2026-10-31 (Binance BTCUSDT 1m). All times New York (DST-aware).

| Config | Trades | Win rate | Avg R | Profit factor | Max DD | Net return | End balance |
|---|---|---|---|---|---|---|---|
| EURUSD Asia BE=on | 131 | 16.8% | -0.31 | 0.50 | 34.7% | -33.5% | $6,650 |
| EURUSD Asia BE=off | 124 | 22.6% | -0.32 | 0.54 | 35.3% | -33.6% | $6,641 |
| EURUSD NY BE=on | 91 | 13.2% | -0.36 | 0.43 | 29.8% | -28.4% | $7,159 |
| EURUSD NY BE=off | 90 | 22.2% | -0.33 | 0.57 | 27.8% | -26.4% | $7,363 |
| XAUUSD Asia BE=on | 185 | 16.2% | -0.24 | 0.58 | 37.1% | -35.4% | $6,464 |
| XAUUSD Asia BE=off | 183 | 26.8% | -0.20 | 0.72 | 32.4% | -30.4% | $6,958 |
| XAUUSD NY BE=on | 127 | 16.5% | -0.31 | 0.48 | 32.6% | -32.0% | $6,803 |
| XAUUSD NY BE=off | 125 | 24.0% | -0.28 | 0.63 | 29.3% | -29.3% | $7,070 |
| NAS100 Asia BE=on | 111 | 17.1% | -0.32 | 0.48 | 34.0% | -30.0% | $6,996 |
| NAS100 Asia BE=off | 109 | 22.9% | -0.31 | 0.56 | 32.7% | -29.5% | $7,054 |
| NAS100 NY BE=on | 175 | 14.9% | -0.32 | 0.46 | 45.5% | -43.4% | $5,665 |
| NAS100 NY BE=off | 168 | 26.2% | -0.21 | 0.72 | 35.1% | -31.2% | $6,881 |
| BTCUSD Asia BE=on | 106 | 18.9% | -0.21 | 0.62 | 28.9% | -20.1% | $7,990 |
| BTCUSD Asia BE=off | 103 | 26.2% | -0.21 | 0.69 | 31.1% | -20.3% | $7,971 |
| BTCUSD NY BE=on | 185 | 20.5% | -0.25 | 0.62 | 39.7% | -38.0% | $6,204 |
| BTCUSD NY BE=off | 182 | 24.7% | -0.26 | 0.66 | 40.0% | -38.2% | $6,176 |

Equity curves: `results/equity_curves.svg`. Monthly tables, half-period split, variants and signal funnel: `results/RESULTS_TABLES.md`.

## Robustness

Avg R / profit factor per variant:

| Variant (BE on) | EURUSD Asia | EURUSD NY | XAUUSD Asia | XAUUSD NY | NAS100 Asia | NAS100 NY | BTCUSD Asia | BTCUSD NY |
|---|---|---|---|---|---|---|---|---|
| RR=1.5 | -0.32 / 0.49 | -0.32 / 0.49 | -0.25 / 0.57 | -0.28 / 0.54 | -0.35 / 0.45 | -0.32 / 0.48 | -0.21 / 0.63 | -0.31 / 0.55 |
| RR=3 | -0.29 / 0.52 | -0.40 / 0.37 | -0.22 / 0.61 | -0.28 / 0.48 | -0.38 / 0.37 | -0.39 / 0.36 | -0.09 / 0.83 | -0.25 / 0.62 |
| MinWick=30 | -0.29 / 0.53 | -0.32 / 0.50 | -0.23 / 0.57 | -0.30 / 0.48 | -0.33 / 0.45 | -0.29 / 0.48 | -0.24 / 0.57 | -0.25 / 0.63 |
| MinWick=50 | -0.31 / 0.51 | -0.33 / 0.46 | -0.32 / 0.49 | -0.23 / 0.58 | -0.37 / 0.42 | -0.35 / 0.42 | -0.24 / 0.58 | -0.22 / 0.64 |
| PendingBars=12 | -0.27 / 0.54 | -0.37 / 0.43 | -0.24 / 0.57 | -0.31 / 0.48 | -0.31 / 0.48 | -0.32 / 0.46 | -0.21 / 0.62 | -0.24 / 0.63 |
| No confluence filter | -0.28 / 0.53 | -0.37 / 0.40 | -0.27 / 0.51 | -0.27 / 0.52 | -0.33 / 0.47 | -0.28 / 0.51 | -0.29 / 0.48 | -0.29 / 0.56 |
| Zero spread | -0.04 / 0.91 | -0.19 / 0.64 | -0.24 / 0.54 | -0.22 / 0.59 | -0.28 / 0.45 | -0.29 / 0.47 | +0.02 / 1.02 | -0.18 / 0.70 |
| Spread x2 | -0.50 / 0.29 | -0.51 / 0.33 | -0.34 / 0.45 | -0.37 / 0.42 | -0.46 / 0.28 | -0.44 / 0.32 | -0.34 / 0.46 | -0.33 / 0.53 |
| Optimistic intrabar fills | -0.29 / 0.52 | -0.36 / 0.43 | -0.20 / 0.65 | -0.29 / 0.50 | -0.32 / 0.48 | -0.23 / 0.61 | -0.13 / 0.76 | -0.25 / 0.63 |
| Optimistic intrabar + zero spread | -0.02 / 0.94 | -0.19 / 0.64 | -0.20 / 0.64 | -0.20 / 0.63 | -0.26 / 0.50 | -0.14 / 0.73 | +0.11 / 1.22 | -0.13 / 0.77 |

- **Half-period split:** every base config is negative in both halves (avg R between −0.07 and −0.54 per half). Some got less bad in the second half, but none turned positive.
- **Parameters:** RR 1.5 / 3, MinWick 30 / 50 and a longer pending expiry all stay clearly negative. Nothing tuned it into profit.
- **Confluence filter:** turning it off makes results worse (more trades, same bad expectancy), so the 15m filter helps a little but not enough.
- **SMT** (EURUSD vs GBPUSD, NAS100 vs US500, BTCUSD vs ETHUSD), as an extra OR-filter or on its own: still negative everywhere (see RESULTS_TABLES.md).
- **Costs:** with zero spread, average R is still −0.04 to −0.29 on every config except BTCUSD Asia (+0.02). So the problem is the signal itself, not just costs.
- **Break-even at 1R:** cuts the win rate from about 25% to about 16%. Net return is about the same or worse (it turns would-be 2R winners into scratches).

## Why it loses (from the trade logs)
- With BE off, the win rate is 22–27%, but a 2R target needs more than 33% just to break even. Limit orders at the body edge get filled
  most often when price keeps pushing through the swept level (adverse selection), and those trades run to the stop.
- About 8–19% of orders are deleted unfilled because price reached the TP first, so many of the best setups never become trades.

## Issues spotted in SweepRB_EA.mq5
1. **The last 5m bar of each entry window is never evaluated** (02:55 Asia, 11:55 NY). When it closes, `GetSession` already says out-of-window, so `OnTick` returns.
2. **An open trade blocks later sessions.** `InpFlattenAtEnd=false` plus `HasOurOrderOrPosition()` means a position left from one session blocks new setups in the next. Trades can also be held over weekends with no time stop.
3. **NY preset doesn't check whether the London range was already taken out** between 05:00 and 09:45. Many 'sweeps' are of levels broken hours earlier. (Also, the 'Asia' preset's range, 09:30–20:00, is really the NY-session range, with entries during Asia.)
4. **A bar that sweeps both the range high and low is only tested as a bearish setup** (`if … else if`).
5. **Bid/ask asymmetry:** sells add the spread to the SL, buys don't. Buy limits sit at a bid-chart body edge but fill on ask, so buys need price to trade a full spread deeper. Break-even moves SL to exactly entry, and because it triggers on ask for sells and bid for buys, BE stop-outs happen within one spread of entry.
6. **Fixed `InpServerToNY`:** in the weeks when your broker's DST and US DST don't line up, every session window shifts by an hour. Check this against your broker.
7. **OB displacement uses ATR(14) of the latest 14 15m bars only,** then applies it to candles up to 24h old. FVG/iFVG/OB overlap is checked over ~99 bars and three zone types, so the filter is permissive.
8. **`NormalizeDouble(lots, 2)`** will mis-round on symbols whose volume step is below 0.01 (some crypto CFDs).
9. **Market-order fallback:** if price is already through the entry, the EA enters at market however far it is, recomputing TP from the worse fill.

None of these is a crash bug. Fixing 1, 2 and 4 would not plausibly turn −0.2 to −0.35R per trade into a profit.
