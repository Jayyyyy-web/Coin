# Round 2: SweepRB diagnostics + FX fix reversal (29 Nov 2026)

Same engine, data, 1-minute pessimistic fill rules and costs as round 1. Break-even OFF.
The Asia preset uses STRICT costs: spread × 1.5 on EURUSD, 2.5 on XAUUSD, 2.0 on NAS100 and 1.0 on BTCUSD.
Full tables: `results/DIAGNOSTICS.md` and `results/FXFIX.md`.

## Short answer
- **SweepRB is still negative everywhere.** Splitting by round numbers or relative volume doesn't produce any subgroup that is reliably positive.
- **SweepRB beats a random body-edge-limit entry** in 4 of 8 configs (XAU Asia, NAS100 NY, BTC Asia and BTC NY, ≤3% of random runs did better). **But trading the opposite direction beats SweepRB in 8 of 8 configs.** Against random market entries, the opposite direction is significantly better in XAU Asia, NAS100 Asia, BTC Asia and BTC NY (0–2% of random runs did better).
  - So the sweep candle does carry information, but mostly in the *continuation* direction, which is Osler's stop-cascade effect.
  - Even then, the best result is about 0R after costs (BTC NY opposite +0.02R; halves +0.05 / +0.00).
- **Plain Turtle Soup** does better per trade than SweepRB in all 8 configs, but it's also negative. The ICT layers don't add value over a simple failed-breakout rule.
- **FX fix:** the regular Tokyo, ECB and London fix legs have gross edges of 0–0.4 bp per trade (mostly t < 2). A raw-spread account costs about 0.8 bp, so they are all negative after costs.
  - **The only candidate is the month-end London 4pm fix, post-fix reversal on GBPUSD (and EURUSD 60m).** It's positive in both halves (2015–20 and 2021–26) net of raw costs: GBPUSD post-60m is +4.1 bp per trade, t = 2.0, with 136 trades over 12 years.
  - USDJPY shows the opposite sign, so this is not the clean "USD factor" the paper describes.
  - Of 640 cells tested, 119 were positive net of raw costs. A t-stat of about 2 is what multiple testing produces by chance, so treat this as a hypothesis, not an edge.

## 1a Round numbers (SweepRB trades split by whether the wick reached a round number beyond the swept level)
- The groups are small (4–64 trades), and the direction of the effect is inconsistent:
  - NAS100 NY, $100 level: +0.05R (40 trades; halves +0.06 / +0.04).
  - XAU Asia, $50 level: −0.10R (10 trades).
  - BTC: round-number wicks are *worse* (−0.72R in NY).
  - EURUSD NY: +1.40R, but on only 5 trades.
- **Stop-cascade bars traded as continuation beat fading them in 7 of 8 configs.** That fits Osler, but only XAUUSD NY is ≥0R: +0.02R over 677 trades (halves −0.01 / +0.05). That's break-even, not an edge.

## 1b Relative volume (range of the hour before the window ÷ 14-session average; BTC also uses real volume)
- There is no consistent pattern across symbols. The best buckets (EURUSD NY high, 0.00R on 15 trades; XAU NY low, −0.04R on 53 trades) are still ≤ 0.
- The first-hour-of-window split uses look-ahead and is shown only as a diagnostic. BTC NY high first-hour volume is +0.12R on 32 trades.

## 1c Benchmarks: avg R per trade (BE off; Asia at strict cost)
| Config | SweepRB | Random (limit) median [p5, p95] | % random ≥ SweepRB | Opposite | SweepRB at market | Random (market) median | Turtle Soup |
|---|---|---|---|---|---|---|---|
| EURUSD Asia | −0.46 | −0.54 [−0.71, −0.36] | 26% | −0.35 | −0.26 | −0.37 | −0.37 |
| EURUSD NY | −0.33 | −0.32 [−0.51, −0.08] | 57% | −0.22 | −0.27 | −0.25 | −0.21 |
| XAUUSD Asia | −0.34 | −0.54 [−0.69, −0.37] | 2% | −0.11 | −0.33 | −0.33 | −0.28 |
| XAUUSD NY | −0.28 | −0.36 [−0.56, −0.13] | 24% | −0.18 | −0.22 | −0.15 | −0.17 |
| NAS100 Asia | −0.48 | −0.58 [−0.77, −0.39] | 18% | −0.18 | −0.24 | −0.39 | −0.37 |
| NAS100 NY | −0.21 | −0.39 [−0.54, −0.23] | 3% | −0.00 | −0.08 | −0.16 | −0.10 |
| BTCUSD Asia | −0.21 | −0.51 [−0.74, −0.27] | 2% | −0.04 | −0.15 | −0.27 | −0.20 |
| BTCUSD NY | −0.26 | −0.47 [−0.62, −0.28] | 2% | +0.02 | −0.29 | −0.21 | −0.07 |

The random benchmark uses the same windows, max 2 trades per session, the same trade frequency, a random direction, SL beyond the bar plus a 20-point buffer, TP 2R, and the same expiry. There were 200 Monte Carlo runs per config for each entry type.

Why everything is negative: the stops are tiny (one 5m candle), so the spread alone costs 4–35% of 1R (see the baseline table in DIAGNOSTICS.md).

## 2 FX fix reversal. Net bp per trade, USD basket (EURUSD, GBPUSD, USDJPY equal weight), 2015-01 to 2026-11
| Fix | Leg (30 min) | Gross | Net raw (≈0.8 bp) | Net retail (≈1.1 bp) | Halves net raw (2015–20 / 2021–26) |
|---|---|---|---|---|---|
| Tokyo 09:55 JST | pre (long USD) | +0.09 | −0.75 | −1.05 | −0.77 / −0.72 |
| Tokyo | post (short USD) | +0.18 | −0.65 | −0.96 | −0.52 / −0.79 |
| ECB 14:15 CET | pre | +0.21 | −0.62 | −0.93 | −0.67 / −0.57 |
| ECB | post | −0.18 | −1.02 | −1.32 | −1.16 / −0.87 |
| London 16:00 (non month-end) | pre | +0.07 | −0.77 | −1.08 | −0.65 / −0.90 |
| London (non month-end) | post | +0.20 | −0.64 | −0.95 | −0.60 / −0.69 |
| London **month-end** | post 60m | +1.88 | +1.05 | +0.74 | +0.12 / +2.06 |
| London month-end, GBPUSD | post 60m | +4.88 | +4.12 (t 2.0) | +3.67 | +4.31 / +3.92 |
| London month-end, GBPUSD | post 30m | +2.47 | +1.71 (t 1.6) | +1.25 | +2.70 / +0.66 |

Conditioning the post-fix leg on a pre-fix USD rise of more than 3 or 5 bp raises the month-end numbers (basket post-60m: +4.5 bp net raw, but only 45 trades). It doesn't rescue the regular fixes.

Caveats:
- Month-end 4pm London spreads and slippage are worse than the constant costs modelled here.
- HistData M1 is bid-only.
- Japanese holidays are not removed from the Tokyo fix.
- The WMR post leg starts 3 minutes after 16:00, so it begins after the 5-minute fix window.

Size of the prize: GBPUSD month-end post-60m makes about 47 bp a year on notional (about 12 trades a year). That's roughly $600 a year per standard lot. It's a small diversifier at most, not a money engine.
