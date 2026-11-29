# SweepRB diagnostics (break-even off)

All runs: EA defaults except break-even OFF. Asia preset uses STRICT costs: spread × EURUSD 1.5×, XAUUSD 2.5×, NAS100 2.0×, BTCUSD 1.0× (gold Asian spreads are 2–3× wider). NY preset uses the normal costs. R = P&L / risk money.

## Baseline (BE off)

| Config | Trades | Win | Avg R | PF | Net | Max DD | Avg stop | Spread as % of 1R |
|---|---|---|---|---|---|---|---|---|
| EURUSD Asia | 116 | 18.1% | -0.46 | 0.44 | -41.6% | 41.6% | 0.00051509 | 35% |
| EURUSD NY | 90 | 22.2% | -0.33 | 0.57 | -26.4% | 27.8% | 0.00064078 | 19% |
| XAUUSD Asia | 177 | 22.0% | -0.34 | 0.57 | -45.0% | 46.4% | 4.1773 | 18% |
| XAUUSD NY | 125 | 24.0% | -0.28 | 0.63 | -29.3% | 29.3% | 5.0357 | 6% |
| NAS100 Asia | 104 | 17.3% | -0.48 | 0.42 | -39.9% | 41.0% | 16.138 | 19% |
| NAS100 NY | 168 | 26.2% | -0.21 | 0.71 | -31.2% | 35.1% | 33.574 | 4% |
| BTCUSD Asia | 103 | 26.2% | -0.21 | 0.71 | -20.3% | 31.1% | 124.31 | 16% |
| BTCUSD NY | 182 | 24.7% | -0.26 | 0.66 | -38.2% | 40.0% | 174.78 | 11% |

## a) Round-number split of SweepRB trades

| Config | Round step | Group | Trades | Win | Avg R | PF |
|---|---|---|---|---|---|---|
| EURUSD Asia | 0.005 | wick reaches round no. | 4 | 0.0% | -1.00 | 0.00 |
| EURUSD Asia | 0.005 | no round no. in wick | 112 | 18.8% | -0.44 | 0.46 |
| EURUSD Asia | 0.01 | wick reaches round no. | 1 | 0.0% | -1.00 | 0.00 |
| EURUSD Asia | 0.01 | no round no. in wick | 115 | 18.3% | -0.45 | 0.45 |
| EURUSD NY | 0.005 | wick reaches round no. | 5 | 80.0% | +1.40 | 8.00 |
| EURUSD NY | 0.005 | no round no. in wick | 85 | 18.8% | -0.44 | 0.46 |
| EURUSD NY | 0.01 | wick reaches round no. | 4 | 75.0% | +1.25 | 6.00 |
| EURUSD NY | 0.01 | no round no. in wick | 86 | 19.8% | -0.41 | 0.49 |
| XAUUSD Asia | 10 | wick reaches round no. | 36 | 25.0% | -0.25 | 0.67 |
| XAUUSD Asia | 10 | no round no. in wick | 141 | 21.3% | -0.36 | 0.54 |
| XAUUSD Asia | 50 | wick reaches round no. | 10 | 30.0% | -0.10 | 0.86 |
| XAUUSD Asia | 50 | no round no. in wick | 167 | 21.6% | -0.35 | 0.55 |
| XAUUSD NY | 10 | wick reaches round no. | 34 | 20.6% | -0.38 | 0.52 |
| XAUUSD NY | 10 | no round no. in wick | 91 | 25.3% | -0.24 | 0.68 |
| XAUUSD NY | 50 | wick reaches round no. | 6 | 16.7% | -0.50 | 0.40 |
| XAUUSD NY | 50 | no round no. in wick | 119 | 24.4% | -0.27 | 0.64 |
| NAS100 Asia | 50 | wick reaches round no. | 13 | 30.8% | -0.08 | 0.89 |
| NAS100 Asia | 50 | no round no. in wick | 91 | 15.4% | -0.54 | 0.36 |
| NAS100 Asia | 100 | wick reaches round no. | 9 | 33.3% | -0.00 | 1.00 |
| NAS100 Asia | 100 | no round no. in wick | 95 | 15.8% | -0.53 | 0.37 |
| NAS100 NY | 50 | wick reaches round no. | 64 | 28.1% | -0.16 | 0.78 |
| NAS100 NY | 50 | no round no. in wick | 104 | 25.0% | -0.25 | 0.67 |
| NAS100 NY | 100 | wick reaches round no. | 40 | 35.0% | +0.05 | 1.08 |
| NAS100 NY | 100 | no round no. in wick | 128 | 23.4% | -0.30 | 0.61 |
| BTCUSD Asia | 500 | wick reaches round no. | 14 | 21.4% | -0.36 | 0.55 |
| BTCUSD Asia | 500 | no round no. in wick | 89 | 27.0% | -0.19 | 0.74 |
| BTCUSD Asia | 1000 | wick reaches round no. | 11 | 18.2% | -0.45 | 0.44 |
| BTCUSD Asia | 1000 | no round no. in wick | 92 | 27.2% | -0.18 | 0.75 |
| BTCUSD NY | 500 | wick reaches round no. | 32 | 9.4% | -0.72 | 0.21 |
| BTCUSD NY | 500 | no round no. in wick | 150 | 28.0% | -0.16 | 0.78 |
| BTCUSD NY | 1000 | wick reaches round no. | 15 | 6.7% | -0.80 | 0.14 |
| BTCUSD NY | 1000 | no round no. in wick | 167 | 26.3% | -0.21 | 0.72 |

### Stop-cascade bars (close beyond a round number beyond the range level), market entry, TP 2R

| Config | Traded as | Trades | Win | Avg R | PF | Net |
|---|---|---|---|---|---|---|
| EURUSD Asia | continue | 105 | 26.7% | -0.20 | 0.73 | -19.6% |
| EURUSD Asia | fade | 130 | 21.5% | -0.35 | 0.55 | -37.5% |
| EURUSD NY | continue | 311 | 25.1% | -0.26 | 0.66 | -55.9% |
| EURUSD NY | fade | 362 | 26.8% | -0.20 | 0.73 | -52.4% |
| XAUUSD Asia | continue | 465 | 31.0% | -0.07 | 0.90 | -29.8% |
| XAUUSD Asia | fade | 519 | 20.4% | -0.39 | 0.51 | -85.9% |
| XAUUSD NY | continue | 677 | 34.1% | +0.02 | 1.03 | +7.3% |
| XAUUSD NY | fade | 743 | 24.0% | -0.28 | 0.63 | -87.3% |
| NAS100 Asia | continue | 358 | 26.8% | -0.20 | 0.73 | -51.8% |
| NAS100 Asia | fade | 389 | 17.5% | -0.48 | 0.42 | -84.7% |
| NAS100 NY | continue | 799 | 31.9% | -0.05 | 0.92 | -40.4% |
| NAS100 NY | fade | 873 | 22.7% | -0.34 | 0.57 | -95.3% |
| BTCUSD Asia | continue | 395 | 28.9% | -0.13 | 0.81 | -43.0% |
| BTCUSD Asia | fade | 457 | 24.3% | -0.27 | 0.64 | -72.0% |
| BTCUSD NY | continue | 887 | 29.7% | -0.11 | 0.84 | -64.7% |
| BTCUSD NY | fade | 985 | 24.8% | -0.26 | 0.66 | -92.3% |

## b) Relative-volume split

`pre_ratio` = range of the hour before the entry window ÷ 14-session average (no look-ahead). `first_ratio` = range of the first hour of the entry window (look-ahead for trades taken in that hour, diagnostic only). `*_vol_ratio` = Binance volume (BTC only; HistData has no volume).

| Config | Metric | Bucket | Trades | Win | Avg R | PF |
|---|---|---|---|---|---|---|
| EURUSD Asia | pre_ratio | low (<0.8x) | 36 | 16.67% | -0.50 | 0.40 |
| EURUSD Asia | pre_ratio | normal | 34 | 17.65% | -0.47 | 0.43 |
| EURUSD Asia | pre_ratio | high (>1.25x) | 42 | 19.05% | -0.43 | 0.47 |
| EURUSD Asia | first_ratio | low (<0.8x) | 28 | 21.43% | -0.36 | 0.54 |
| EURUSD Asia | first_ratio | normal | 48 | 18.75% | -0.44 | 0.46 |
| EURUSD Asia | first_ratio | high (>1.25x) | 33 | 15.15% | -0.55 | 0.36 |
| EURUSD NY | pre_ratio | low (<0.8x) | 50 | 20.00% | -0.40 | 0.50 |
| EURUSD NY | pre_ratio | normal | 19 | 15.79% | -0.53 | 0.37 |
| EURUSD NY | pre_ratio | high (>1.25x) | 15 | 33.33% | -0.00 | 1.00 |
| EURUSD NY | first_ratio | low (<0.8x) | 37 | 21.62% | -0.35 | 0.55 |
| EURUSD NY | first_ratio | normal | 34 | 20.59% | -0.38 | 0.52 |
| EURUSD NY | first_ratio | high (>1.25x) | 14 | 21.43% | -0.36 | 0.55 |
| XAUUSD Asia | pre_ratio | low (<0.8x) | 64 | 26.56% | -0.20 | 0.72 |
| XAUUSD Asia | pre_ratio | normal | 39 | 10.26% | -0.69 | 0.23 |
| XAUUSD Asia | pre_ratio | high (>1.25x) | 51 | 23.53% | -0.29 | 0.62 |
| XAUUSD Asia | first_ratio | low (<0.8x) | 56 | 10.71% | -0.68 | 0.24 |
| XAUUSD Asia | first_ratio | normal | 53 | 20.75% | -0.38 | 0.52 |
| XAUUSD Asia | first_ratio | high (>1.25x) | 48 | 31.25% | -0.06 | 0.91 |
| XAUUSD NY | pre_ratio | low (<0.8x) | 53 | 32.08% | -0.04 | 0.94 |
| XAUUSD NY | pre_ratio | normal | 41 | 19.51% | -0.42 | 0.48 |
| XAUUSD NY | pre_ratio | high (>1.25x) | 13 | 23.08% | -0.31 | 0.60 |
| XAUUSD NY | first_ratio | low (<0.8x) | 48 | 35.42% | +0.06 | 1.10 |
| XAUUSD NY | first_ratio | normal | 40 | 12.50% | -0.63 | 0.28 |
| XAUUSD NY | first_ratio | high (>1.25x) | 19 | 31.58% | -0.05 | 0.92 |
| NAS100 Asia | pre_ratio | low (<0.8x) | 25 | 8.00% | -0.76 | 0.17 |
| NAS100 Asia | pre_ratio | normal | 29 | 24.14% | -0.28 | 0.64 |
| NAS100 Asia | pre_ratio | high (>1.25x) | 28 | 21.43% | -0.36 | 0.55 |
| NAS100 Asia | first_ratio | low (<0.8x) | 28 | 21.43% | -0.36 | 0.55 |
| NAS100 Asia | first_ratio | normal | 29 | 10.34% | -0.69 | 0.23 |
| NAS100 Asia | first_ratio | high (>1.25x) | 27 | 18.52% | -0.44 | 0.45 |
| NAS100 NY | pre_ratio | low (<0.8x) | 62 | 24.19% | -0.27 | 0.64 |
| NAS100 NY | pre_ratio | normal | 55 | 25.45% | -0.24 | 0.68 |
| NAS100 NY | pre_ratio | high (>1.25x) | 34 | 20.59% | -0.38 | 0.52 |
| NAS100 NY | first_ratio | low (<0.8x) | 49 | 30.61% | -0.08 | 0.88 |
| NAS100 NY | first_ratio | normal | 70 | 18.57% | -0.44 | 0.46 |
| NAS100 NY | first_ratio | high (>1.25x) | 32 | 25.00% | -0.25 | 0.67 |
| BTCUSD Asia | pre_ratio | low (<0.8x) | 52 | 26.92% | -0.19 | 0.74 |
| BTCUSD Asia | pre_ratio | normal | 20 | 20.00% | -0.40 | 0.50 |
| BTCUSD Asia | pre_ratio | high (>1.25x) | 31 | 29.03% | -0.13 | 0.82 |
| BTCUSD Asia | pre_vol_ratio | low (<0.8x) | 57 | 28.07% | -0.16 | 0.78 |
| BTCUSD Asia | pre_vol_ratio | normal | 14 | 28.57% | -0.14 | 0.80 |
| BTCUSD Asia | pre_vol_ratio | high (>1.25x) | 32 | 21.88% | -0.34 | 0.56 |
| BTCUSD Asia | first_ratio | low (<0.8x) | 43 | 23.26% | -0.30 | 0.61 |
| BTCUSD Asia | first_ratio | normal | 25 | 28.00% | -0.16 | 0.78 |
| BTCUSD Asia | first_ratio | high (>1.25x) | 35 | 28.57% | -0.14 | 0.80 |
| BTCUSD Asia | first_vol_ratio | low (<0.8x) | 51 | 27.45% | -0.18 | 0.76 |
| BTCUSD Asia | first_vol_ratio | normal | 18 | 38.89% | +0.17 | 1.27 |
| BTCUSD Asia | first_vol_ratio | high (>1.25x) | 34 | 17.65% | -0.47 | 0.43 |
| BTCUSD NY | pre_ratio | low (<0.8x) | 71 | 21.13% | -0.37 | 0.54 |
| BTCUSD NY | pre_ratio | normal | 72 | 23.61% | -0.29 | 0.62 |
| BTCUSD NY | pre_ratio | high (>1.25x) | 38 | 31.58% | -0.05 | 0.92 |
| BTCUSD NY | pre_vol_ratio | low (<0.8x) | 90 | 17.78% | -0.47 | 0.43 |
| BTCUSD NY | pre_vol_ratio | normal | 60 | 31.67% | -0.05 | 0.93 |
| BTCUSD NY | pre_vol_ratio | high (>1.25x) | 31 | 29.03% | -0.13 | 0.82 |
| BTCUSD NY | first_ratio | low (<0.8x) | 65 | 24.62% | -0.26 | 0.65 |
| BTCUSD NY | first_ratio | normal | 69 | 18.84% | -0.43 | 0.46 |
| BTCUSD NY | first_ratio | high (>1.25x) | 47 | 31.91% | -0.04 | 0.94 |
| BTCUSD NY | first_vol_ratio | low (<0.8x) | 91 | 23.08% | -0.31 | 0.60 |
| BTCUSD NY | first_vol_ratio | normal | 58 | 18.97% | -0.43 | 0.47 |
| BTCUSD NY | first_vol_ratio | high (>1.25x) | 32 | 37.50% | +0.12 | 1.20 |

## c) Benchmarks (same hours, same SL/TP geometry), random = 200 Monte Carlo runs

| Config | SweepRB avg R | Random p5 | p25 | median | p75 | p95 | % random runs ≥ SweepRB | Opposite | Market-entry SweepRB | Turtle Soup |
|---|---|---|---|---|---|---|---|---|---|---|
| EURUSD Asia | -0.46 | -0.71 | -0.60 | -0.54 | -0.45 | -0.36 | 26% | -0.35 (148) | -0.26 (141) | -0.37 (734) |
| EURUSD NY | -0.33 | -0.51 | -0.39 | -0.32 | -0.22 | -0.08 | 57% | -0.22 (108) | -0.27 (104) | -0.21 (359) |
| XAUUSD Asia | -0.34 | -0.69 | -0.60 | -0.54 | -0.47 | -0.37 | 2% | -0.11 (209) | -0.33 (207) | -0.28 (833) |
| XAUUSD NY | -0.28 | -0.56 | -0.43 | -0.36 | -0.28 | -0.13 | 24% | -0.18 (143) | -0.22 (149) | -0.17 (374) |
| NAS100 Asia | -0.48 | -0.77 | -0.67 | -0.58 | -0.50 | -0.39 | 18% | -0.18 (132) | -0.24 (134) | -0.37 (827) |
| NAS100 NY | -0.21 | -0.54 | -0.46 | -0.39 | -0.33 | -0.23 | 3% | -0.00 (198) | -0.08 (195) | -0.10 (404) |
| BTCUSD Asia | -0.21 | -0.74 | -0.60 | -0.51 | -0.41 | -0.27 | 2% | -0.04 (131) | -0.15 (127) | -0.20 (1056) |
| BTCUSD NY | -0.26 | -0.62 | -0.53 | -0.47 | -0.39 | -0.28 | 2% | +0.02 (217) | -0.29 (217) | -0.07 (445) |

Benchmark cells show avg R (trades). Full numbers in `diag_*.csv`.

## d) Extra checks

### Random benchmark with MARKET entry at the next open (200 runs; SL beyond the random bar, TP 2R)

| Config | Market-entry SweepRB avg R | Opposite avg R | Random-market p5 | median | p95 | % random ≥ market-entry SweepRB | % random ≥ opposite |
|---|---|---|---|---|---|---|---|
| EURUSD Asia | -0.26 | -0.35 | -0.52 | -0.37 | -0.23 | 11% | 44% |
| EURUSD NY | -0.27 | -0.22 | -0.45 | -0.25 | -0.05 | 55% | 38% |
| XAUUSD Asia | -0.33 | -0.11 | -0.48 | -0.33 | -0.18 | 51% | 0% |
| XAUUSD NY | -0.22 | -0.18 | -0.30 | -0.15 | +0.05 | 70% | 62% |
| NAS100 Asia | -0.24 | -0.18 | -0.56 | -0.39 | -0.20 | 8% | 2% |
| NAS100 NY | -0.08 | -0.00 | -0.31 | -0.16 | +0.01 | 22% | 6% |
| BTCUSD Asia | -0.15 | -0.04 | -0.45 | -0.27 | -0.10 | 14% | 1% |
| BTCUSD NY | -0.29 | +0.02 | -0.37 | -0.21 | -0.07 | 81% | 0% |

### Half-period split for every cell that came out at or above 0R

| Cell | Trades | Avg R | H1 trades | H1 avg R | H2 trades | H2 avg R |
|---|---|---|---|---|---|---|
| EURUSD NY SweepRB wick reaches round 0.005 | 5 | +1.40 | 4 | +1.25 | 1 | +2.00 |
| EURUSD NY SweepRB wick reaches round 0.01 | 4 | +1.25 | 3 | +1.00 | 1 | +2.00 |
| XAUUSD NY cascade continuation | 677 | +0.02 | 298 | -0.01 | 379 | +0.05 |
| NAS100 NY SweepRB wick reaches round 100 | 40 | +0.05 | 17 | +0.06 | 23 | +0.04 |
| BTCUSD NY opposite direction | 217 | +0.02 | 94 | +0.05 | 123 | +0.00 |
