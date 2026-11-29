# FX fix reversal study

Data: HistData M1 (bid) EURUSD, GBPUSD, USDJPY, 2015-01 → 2026-11-13. Fix times converted with tz rules (Tokyo 09:55 JST, ECB 14:15 Europe/Berlin, WMR 16:00 Europe/London), so DST is handled.
Returns are in basis points of notional per trade (1 bp ≈ 1 pip on EURUSD at 1.00).
Costs per round trip: raw-spread ECN = EURUSD 0.2 pip, GBPUSD 0.3 pip, USDJPY 0.3 pip + $7/lot; retail = EURUSD 1.2 pip, GBPUSD 1.6 pip, USDJPY 1.4 pip. USD basket = equal-weight average of the 3 pairs (costs averaged too).

## Headline: USD basket, every period

| Fix | Period | Leg | W (min) | Condition | N | Gross bp | t | Hit % | Net raw bp | t (raw) | Net retail bp |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Tokyo | 2015-2026 | pre | 30 | all | 3063 | +0.09 | +1.1 | 51 | -0.75 | -9.0 | -1.05 |
| Tokyo | 2015-2026 | post | 30 | all | 3063 | +0.18 | +1.8 | 51 | -0.65 | -6.4 | -0.96 |
| Tokyo | 2015-2026 | post | 30 | pre60 USD > 3bp | 744 | -0.09 | -0.4 | 48 | -0.93 | -4.0 | -1.23 |
| Tokyo | 2015-2026 | pre | 60 | all | 2990 | +0.15 | +1.3 | 50 | -0.68 | -5.7 | -0.99 |
| Tokyo | 2015-2026 | post | 60 | all | 3063 | +0.17 | +1.2 | 50 | -0.66 | -4.7 | -0.97 |
| Tokyo | 2015-2026 | post | 60 | pre60 USD > 3bp | 744 | +0.35 | +1.0 | 51 | -0.49 | -1.4 | -0.79 |
| Tokyo | 2025-2026 | pre | 30 | all | 484 | +0.24 | +1.0 | 53 | -0.57 | -2.5 | -0.82 |
| Tokyo | 2025-2026 | post | 30 | all | 484 | +0.47 | +1.7 | 52 | -0.34 | -1.2 | -0.58 |
| Tokyo | 2025-2026 | post | 30 | pre60 USD > 3bp | 132 | +0.29 | +0.5 | 47 | -0.52 | -1.0 | -0.77 |
| Tokyo | 2025-2026 | pre | 60 | all | 484 | -0.18 | -0.6 | 49 | -1.00 | -3.1 | -1.24 |
| Tokyo | 2025-2026 | post | 60 | all | 484 | +0.94 | +2.6 | 52 | +0.13 | +0.3 | -0.12 |
| Tokyo | 2025-2026 | post | 60 | pre60 USD > 3bp | 132 | +1.68 | +2.2 | 55 | +0.87 | +1.1 | +0.62 |
| Tokyo | 2015-2020 | pre | 30 | all | 1555 | +0.07 | +0.6 | 51 | -0.77 | -6.9 | -1.11 |
| Tokyo | 2015-2020 | post | 30 | all | 1556 | +0.31 | +2.2 | 52 | -0.52 | -3.7 | -0.86 |
| Tokyo | 2015-2020 | post | 30 | pre60 USD > 3bp | 368 | -0.22 | -0.6 | 50 | -1.06 | -3.1 | -1.39 |
| Tokyo | 2015-2020 | pre | 60 | all | 1554 | +0.19 | +1.2 | 50 | -0.65 | -4.1 | -0.99 |
| Tokyo | 2015-2020 | post | 60 | all | 1556 | +0.30 | +1.5 | 50 | -0.53 | -2.7 | -0.87 |
| Tokyo | 2015-2020 | post | 60 | pre60 USD > 3bp | 368 | +0.17 | +0.4 | 50 | -0.66 | -1.4 | -1.00 |
| Tokyo | 2021-2026 | pre | 30 | all | 1508 | +0.11 | +0.9 | 51 | -0.72 | -5.8 | -1.00 |
| Tokyo | 2021-2026 | post | 30 | all | 1507 | +0.05 | +0.3 | 50 | -0.79 | -5.4 | -1.07 |
| Tokyo | 2021-2026 | post | 30 | pre60 USD > 3bp | 376 | +0.04 | +0.1 | 46 | -0.80 | -2.5 | -1.08 |
| Tokyo | 2021-2026 | pre | 60 | all | 1436 | +0.12 | +0.6 | 51 | -0.72 | -4.0 | -0.99 |
| Tokyo | 2021-2026 | post | 60 | all | 1507 | +0.05 | +0.2 | 49 | -0.79 | -3.9 | -1.07 |
| Tokyo | 2021-2026 | post | 60 | pre60 USD > 3bp | 376 | +0.53 | +1.1 | 53 | -0.31 | -0.7 | -0.59 |
| ECB | 2015-2026 | pre | 30 | all | 2971 | +0.21 | +1.8 | 51 | -0.62 | -5.2 | -0.93 |
| ECB | 2015-2026 | post | 30 | all | 3062 | -0.18 | -1.0 | 49 | -1.02 | -5.8 | -1.32 |
| ECB | 2015-2026 | post | 30 | pre60 USD > 3bp | 1035 | -0.26 | -1.0 | 51 | -1.10 | -4.4 | -1.41 |
| ECB | 2015-2026 | pre | 60 | all | 2971 | +0.42 | +2.6 | 53 | -0.42 | -2.6 | -0.72 |
| ECB | 2015-2026 | post | 60 | all | 2999 | -0.32 | -1.4 | 49 | -1.16 | -5.1 | -1.47 |
| ECB | 2015-2026 | post | 60 | pre60 USD > 3bp | 1032 | -0.27 | -0.7 | 48 | -1.11 | -3.0 | -1.41 |
| ECB | 2025-2026 | pre | 30 | all | 485 | -0.15 | -0.6 | 53 | -0.96 | -3.8 | -1.20 |
| ECB | 2025-2026 | post | 30 | all | 485 | -0.10 | -0.3 | 49 | -0.92 | -2.7 | -1.16 |
| ECB | 2025-2026 | post | 30 | pre60 USD > 3bp | 171 | +0.24 | +0.4 | 48 | -0.57 | -0.9 | -0.82 |
| ECB | 2025-2026 | pre | 60 | all | 485 | -0.02 | -0.0 | 52 | -0.83 | -2.1 | -1.07 |
| ECB | 2025-2026 | post | 60 | all | 485 | -0.28 | -0.6 | 49 | -1.09 | -2.4 | -1.33 |
| ECB | 2025-2026 | post | 60 | pre60 USD > 3bp | 171 | +0.39 | +0.5 | 50 | -0.42 | -0.5 | -0.67 |
| ECB | 2015-2020 | pre | 30 | all | 1554 | +0.17 | +1.0 | 51 | -0.67 | -4.0 | -1.00 |
| ECB | 2015-2020 | post | 30 | all | 1554 | -0.32 | -1.5 | 49 | -1.16 | -5.4 | -1.49 |
| ECB | 2015-2020 | post | 30 | pre60 USD > 3bp | 538 | -0.33 | -0.9 | 51 | -1.17 | -3.3 | -1.50 |
| ECB | 2015-2020 | pre | 60 | all | 1554 | +0.41 | +1.9 | 53 | -0.43 | -1.9 | -0.76 |
| ECB | 2015-2020 | post | 60 | all | 1554 | -0.36 | -1.2 | 50 | -1.19 | -4.1 | -1.53 |
| ECB | 2015-2020 | post | 60 | pre60 USD > 3bp | 538 | -0.30 | -0.6 | 50 | -1.14 | -2.1 | -1.47 |
| ECB | 2021-2026 | pre | 30 | all | 1417 | +0.26 | +1.5 | 52 | -0.57 | -3.3 | -0.85 |
| ECB | 2021-2026 | post | 30 | all | 1508 | -0.04 | -0.1 | 49 | -0.87 | -3.1 | -1.15 |
| ECB | 2021-2026 | post | 30 | pre60 USD > 3bp | 497 | -0.19 | -0.5 | 51 | -1.02 | -2.8 | -1.30 |
| ECB | 2021-2026 | pre | 60 | all | 1417 | +0.43 | +1.8 | 52 | -0.40 | -1.7 | -0.68 |
| ECB | 2021-2026 | post | 60 | all | 1445 | -0.29 | -0.8 | 48 | -1.12 | -3.2 | -1.40 |
| ECB | 2021-2026 | post | 60 | pre60 USD > 3bp | 494 | -0.24 | -0.5 | 46 | -1.08 | -2.2 | -1.35 |
| London (non month-end) | 2015-2026 | pre | 30 | all | 2861 | +0.07 | +0.4 | 50 | -0.77 | -4.5 | -1.08 |
| London (non month-end) | 2015-2026 | post | 30 | all | 2925 | +0.20 | +1.3 | 50 | -0.64 | -4.2 | -0.95 |
| London (non month-end) | 2015-2026 | post | 30 | pre60 USD > 3bp | 1094 | +0.44 | +1.7 | 52 | -0.40 | -1.5 | -0.70 |
| London (non month-end) | 2015-2026 | pre | 60 | all | 2861 | -0.04 | -0.1 | 50 | -0.87 | -3.6 | -1.18 |
| London (non month-end) | 2015-2026 | post | 60 | all | 2836 | +0.12 | +0.6 | 50 | -0.71 | -3.5 | -1.02 |
| London (non month-end) | 2015-2026 | post | 60 | pre60 USD > 3bp | 1082 | +0.25 | +0.7 | 51 | -0.59 | -1.7 | -0.89 |
| London (non month-end) | 2025-2026 | pre | 30 | all | 463 | +0.19 | +0.5 | 51 | -0.62 | -1.5 | -0.86 |
| London (non month-end) | 2025-2026 | post | 30 | all | 463 | +0.28 | +0.9 | 52 | -0.53 | -1.6 | -0.77 |
| London (non month-end) | 2025-2026 | post | 30 | pre60 USD > 3bp | 183 | +1.07 | +2.0 | 57 | +0.26 | +0.5 | +0.01 |
| London (non month-end) | 2025-2026 | pre | 60 | all | 463 | +0.13 | +0.2 | 52 | -0.68 | -1.3 | -0.92 |
| London (non month-end) | 2025-2026 | post | 60 | all | 463 | -0.26 | -0.6 | 49 | -1.07 | -2.5 | -1.32 |
| London (non month-end) | 2025-2026 | post | 60 | pre60 USD > 3bp | 183 | +0.90 | +1.4 | 52 | +0.09 | +0.1 | -0.15 |
| London (non month-end) | 2015-2020 | pre | 30 | all | 1483 | +0.19 | +0.8 | 50 | -0.65 | -2.8 | -0.98 |
| London (non month-end) | 2015-2020 | post | 30 | all | 1483 | +0.24 | +1.1 | 50 | -0.60 | -2.8 | -0.93 |
| London (non month-end) | 2015-2020 | post | 30 | pre60 USD > 3bp | 563 | +0.40 | +1.1 | 52 | -0.44 | -1.2 | -0.77 |
| London (non month-end) | 2015-2020 | pre | 60 | all | 1483 | +0.06 | +0.2 | 50 | -0.78 | -2.3 | -1.11 |
| London (non month-end) | 2015-2020 | post | 60 | all | 1483 | +0.14 | +0.5 | 51 | -0.70 | -2.5 | -1.03 |
| London (non month-end) | 2015-2020 | post | 60 | pre60 USD > 3bp | 563 | +0.34 | +0.7 | 52 | -0.49 | -1.0 | -0.83 |
| London (non month-end) | 2021-2026 | pre | 30 | all | 1378 | -0.07 | -0.3 | 50 | -0.90 | -3.6 | -1.18 |
| London (non month-end) | 2021-2026 | post | 30 | all | 1442 | +0.15 | +0.7 | 50 | -0.69 | -3.2 | -0.96 |
| London (non month-end) | 2021-2026 | post | 30 | pre60 USD > 3bp | 531 | +0.48 | +1.3 | 53 | -0.35 | -0.9 | -0.63 |
| London (non month-end) | 2021-2026 | pre | 60 | all | 1378 | -0.14 | -0.4 | 49 | -0.98 | -2.7 | -1.25 |
| London (non month-end) | 2021-2026 | post | 60 | all | 1353 | +0.10 | +0.4 | 50 | -0.73 | -2.5 | -1.01 |
| London (non month-end) | 2021-2026 | post | 60 | pre60 USD > 3bp | 519 | +0.15 | +0.3 | 50 | -0.69 | -1.4 | -0.97 |
| London month-end | 2015-2026 | pre | 30 | all | 138 | -0.61 | -0.6 | 46 | -1.44 | -1.5 | -1.75 |
| London month-end | 2015-2026 | post | 30 | all | 139 | +0.75 | +0.9 | 46 | -0.09 | -0.1 | -0.40 |
| London month-end | 2015-2026 | post | 30 | pre60 USD > 3bp | 46 | +2.99 | +2.2 | 54 | +2.16 | +1.6 | +1.84 |
| London month-end | 2015-2026 | pre | 60 | all | 138 | +0.33 | +0.3 | 48 | -0.51 | -0.4 | -0.81 |
| London month-end | 2015-2026 | post | 60 | all | 136 | +1.88 | +1.4 | 52 | +1.05 | +0.8 | +0.74 |
| London month-end | 2015-2026 | post | 60 | pre60 USD > 3bp | 45 | +5.34 | +2.0 | 58 | +4.50 | +1.7 | +4.18 |
| London month-end | 2025-2026 | pre | 30 | all | 22 | -0.76 | -0.4 | 55 | -1.57 | -0.8 | -1.81 |
| London month-end | 2025-2026 | post | 30 | all | 22 | +3.93 | +2.3 | 59 | +3.11 | +1.9 | +2.87 |
| London month-end | 2025-2026 | post | 30 | pre60 USD > 3bp | 4 | – | – | nan | – | – | – |
| London month-end | 2025-2026 | pre | 60 | all | 22 | -1.19 | -0.5 | 50 | -2.01 | -0.9 | -2.25 |
| London month-end | 2025-2026 | post | 60 | all | 22 | +6.66 | +2.3 | 64 | +5.85 | +2.0 | +5.60 |
| London month-end | 2025-2026 | post | 60 | pre60 USD > 3bp | 4 | – | – | nan | – | – | – |
| London month-end | 2015-2020 | pre | 30 | all | 71 | -1.07 | -1.1 | 48 | -1.91 | -2.0 | -2.24 |
| London month-end | 2015-2020 | post | 30 | all | 71 | +0.75 | +0.6 | 45 | -0.08 | -0.1 | -0.42 |
| London month-end | 2015-2020 | post | 30 | pre60 USD > 3bp | 22 | +4.09 | +2.1 | 59 | +3.25 | +1.6 | +2.91 |
| London month-end | 2015-2020 | pre | 60 | all | 71 | -1.06 | -0.9 | 45 | -1.90 | -1.5 | -2.24 |
| London month-end | 2015-2020 | post | 60 | all | 71 | +0.96 | +0.5 | 52 | +0.12 | +0.1 | -0.22 |
| London month-end | 2015-2020 | post | 60 | pre60 USD > 3bp | 22 | +6.55 | +1.8 | 59 | +5.72 | +1.6 | +5.38 |
| London month-end | 2021-2026 | pre | 30 | all | 67 | -0.11 | -0.1 | 43 | -0.95 | -0.5 | -1.23 |
| London month-end | 2021-2026 | post | 30 | all | 68 | +0.74 | +0.7 | 47 | -0.10 | -0.1 | -0.38 |
| London month-end | 2021-2026 | post | 30 | pre60 USD > 3bp | 24 | +2.00 | +1.0 | 50 | +1.15 | +0.6 | +0.86 |
| London month-end | 2021-2026 | pre | 60 | all | 67 | +1.81 | +0.8 | 51 | +0.97 | +0.5 | +0.69 |
| London month-end | 2021-2026 | post | 60 | all | 65 | +2.89 | +1.5 | 52 | +2.06 | +1.1 | +1.78 |
| London month-end | 2021-2026 | post | 60 | pre60 USD > 3bp | 23 | +4.17 | +1.1 | 57 | +3.33 | +0.8 | +3.04 |

## Per pair, full period

| Pair | Fix | Leg | W | Condition | N | Gross bp | t | Net raw bp | Net retail bp |
|---|---|---|---|---|---|---|---|---|---|
| EURUSD | Tokyo | pre | 30 | all | 3029 | +0.02 | +0.2 | -0.79 | -1.05 |
| EURUSD | Tokyo | post | 30 | all | 3031 | +0.09 | +0.8 | -0.72 | -0.99 |
| EURUSD | Tokyo | post | 30 | pre60 USD > 0bp | 1486 | +0.33 | +2.3 | -0.47 | -0.74 |
| EURUSD | Tokyo | post | 30 | pre60 USD > 3bp | 711 | +0.35 | +1.4 | -0.46 | -0.72 |
| EURUSD | Tokyo | post | 30 | pre60 USD > 5bp | 407 | +0.40 | +1.1 | -0.41 | -0.68 |
| EURUSD | Tokyo | pre | 60 | all | 2970 | +0.10 | +0.8 | -0.71 | -0.98 |
| EURUSD | Tokyo | post | 60 | all | 3030 | +0.16 | +1.2 | -0.64 | -0.91 |
| EURUSD | Tokyo | post | 60 | pre60 USD > 0bp | 1486 | +0.49 | +2.5 | -0.31 | -0.58 |
| EURUSD | Tokyo | post | 60 | pre60 USD > 3bp | 711 | +0.69 | +2.1 | -0.12 | -0.39 |
| EURUSD | Tokyo | post | 60 | pre60 USD > 5bp | 407 | +0.74 | +1.5 | -0.07 | -0.34 |
| EURUSD | ECB | pre | 30 | all | 2966 | +0.10 | +0.7 | -0.70 | -0.97 |
| EURUSD | ECB | post | 30 | all | 3016 | -0.31 | -1.5 | -1.11 | -1.38 |
| EURUSD | ECB | post | 30 | pre60 USD > 0bp | 1523 | -0.46 | -1.8 | -1.26 | -1.53 |
| EURUSD | ECB | post | 30 | pre60 USD > 3bp | 1117 | -0.56 | -1.8 | -1.37 | -1.64 |
| EURUSD | ECB | post | 30 | pre60 USD > 5bp | 842 | -0.83 | -2.2 | -1.64 | -1.91 |
| EURUSD | ECB | pre | 60 | all | 2966 | +0.47 | +2.4 | -0.34 | -0.60 |
| EURUSD | ECB | post | 60 | all | 2973 | -0.62 | -2.3 | -1.43 | -1.69 |
| EURUSD | ECB | post | 60 | pre60 USD > 0bp | 1520 | -0.61 | -1.6 | -1.41 | -1.68 |
| EURUSD | ECB | post | 60 | pre60 USD > 3bp | 1115 | -0.62 | -1.3 | -1.43 | -1.69 |
| EURUSD | ECB | post | 60 | pre60 USD > 5bp | 840 | -1.00 | -1.8 | -1.81 | -2.08 |
| EURUSD | London (non month-end) | pre | 30 | all | 2838 | +0.27 | +1.4 | -0.53 | -0.80 |
| EURUSD | London (non month-end) | post | 30 | all | 2885 | +0.34 | +1.9 | -0.46 | -0.73 |
| EURUSD | London (non month-end) | post | 30 | pre60 USD > 0bp | 1417 | +0.27 | +1.0 | -0.53 | -0.80 |
| EURUSD | London (non month-end) | post | 30 | pre60 USD > 3bp | 1138 | +0.19 | +0.6 | -0.61 | -0.88 |
| EURUSD | London (non month-end) | post | 30 | pre60 USD > 5bp | 972 | +0.20 | +0.6 | -0.61 | -0.88 |
| EURUSD | London (non month-end) | pre | 60 | all | 2838 | +0.10 | +0.4 | -0.70 | -0.97 |
| EURUSD | London (non month-end) | post | 60 | all | 2830 | +0.08 | +0.3 | -0.73 | -0.99 |
| EURUSD | London (non month-end) | post | 60 | pre60 USD > 0bp | 1412 | +0.02 | +0.1 | -0.79 | -1.05 |
| EURUSD | London (non month-end) | post | 60 | pre60 USD > 3bp | 1133 | +0.00 | +0.0 | -0.80 | -1.07 |
| EURUSD | London (non month-end) | post | 60 | pre60 USD > 5bp | 968 | -0.02 | -0.0 | -0.83 | -1.09 |
| EURUSD | London month-end | pre | 30 | all | 135 | +0.36 | +0.3 | -0.44 | -0.71 |
| EURUSD | London month-end | post | 30 | all | 137 | +0.86 | +0.9 | +0.06 | -0.21 |
| EURUSD | London month-end | post | 30 | pre60 USD > 0bp | 72 | +2.39 | +1.8 | +1.59 | +1.32 |
| EURUSD | London month-end | post | 30 | pre60 USD > 3bp | 56 | +2.07 | +1.4 | +1.27 | +1.00 |
| EURUSD | London month-end | post | 30 | pre60 USD > 5bp | 53 | +2.12 | +1.4 | +1.31 | +1.04 |
| EURUSD | London month-end | pre | 60 | all | 135 | +2.00 | +1.3 | +1.20 | +0.93 |
| EURUSD | London month-end | post | 60 | all | 135 | +2.02 | +1.2 | +1.22 | +0.95 |
| EURUSD | London month-end | post | 60 | pre60 USD > 0bp | 72 | +5.88 | +2.3 | +5.08 | +4.82 |
| EURUSD | London month-end | post | 60 | pre60 USD > 3bp | 56 | +5.56 | +1.9 | +4.75 | +4.48 |
| EURUSD | London month-end | post | 60 | pre60 USD > 5bp | 53 | +5.13 | +1.6 | +4.33 | +4.06 |
| GBPUSD | Tokyo | pre | 30 | all | 3027 | -0.08 | -0.8 | -0.84 | -1.29 |
| GBPUSD | Tokyo | post | 30 | all | 3027 | +0.05 | +0.5 | -0.71 | -1.16 |
| GBPUSD | Tokyo | post | 30 | pre60 USD > 0bp | 1457 | +0.31 | +1.9 | -0.45 | -0.90 |
| GBPUSD | Tokyo | post | 30 | pre60 USD > 3bp | 723 | +0.45 | +1.7 | -0.31 | -0.77 |
| GBPUSD | Tokyo | post | 30 | pre60 USD > 5bp | 419 | +0.61 | +1.5 | -0.16 | -0.62 |
| GBPUSD | Tokyo | pre | 60 | all | 2974 | +0.20 | +1.2 | -0.56 | -1.02 |
| GBPUSD | Tokyo | post | 60 | all | 3026 | +0.04 | +0.3 | -0.72 | -1.17 |
| GBPUSD | Tokyo | post | 60 | pre60 USD > 0bp | 1457 | +0.20 | +0.9 | -0.56 | -1.01 |
| GBPUSD | Tokyo | post | 60 | pre60 USD > 3bp | 723 | +0.27 | +0.8 | -0.49 | -0.95 |
| GBPUSD | Tokyo | post | 60 | pre60 USD > 5bp | 419 | +0.52 | +0.9 | -0.25 | -0.71 |
| GBPUSD | ECB | pre | 30 | all | 2962 | +0.35 | +1.8 | -0.41 | -0.87 |
| GBPUSD | ECB | post | 30 | all | 3011 | -0.20 | -1.0 | -0.96 | -1.41 |
| GBPUSD | ECB | post | 30 | pre60 USD > 0bp | 1537 | -0.31 | -1.1 | -1.06 | -1.52 |
| GBPUSD | ECB | post | 30 | pre60 USD > 3bp | 1178 | -0.37 | -1.2 | -1.13 | -1.58 |
| GBPUSD | ECB | post | 30 | pre60 USD > 5bp | 950 | -0.52 | -1.5 | -1.28 | -1.74 |
| GBPUSD | ECB | pre | 60 | all | 2962 | +0.46 | +1.8 | -0.29 | -0.75 |
| GBPUSD | ECB | post | 60 | all | 2975 | -0.08 | -0.3 | -0.84 | -1.30 |
| GBPUSD | ECB | post | 60 | pre60 USD > 0bp | 1536 | +0.04 | +0.1 | -0.72 | -1.18 |
| GBPUSD | ECB | post | 60 | pre60 USD > 3bp | 1177 | +0.04 | +0.1 | -0.72 | -1.18 |
| GBPUSD | ECB | post | 60 | pre60 USD > 5bp | 949 | -0.05 | -0.1 | -0.81 | -1.27 |
| GBPUSD | London (non month-end) | pre | 30 | all | 2839 | -0.13 | -0.5 | -0.88 | -1.34 |
| GBPUSD | London (non month-end) | post | 30 | all | 2887 | +0.25 | +1.3 | -0.51 | -0.97 |
| GBPUSD | London (non month-end) | post | 30 | pre60 USD > 0bp | 1435 | +0.31 | +1.0 | -0.45 | -0.91 |
| GBPUSD | London (non month-end) | post | 30 | pre60 USD > 3bp | 1176 | +0.43 | +1.3 | -0.33 | -0.79 |
| GBPUSD | London (non month-end) | post | 30 | pre60 USD > 5bp | 995 | +0.25 | +0.7 | -0.51 | -0.97 |
| GBPUSD | London (non month-end) | pre | 60 | all | 2839 | -0.02 | -0.1 | -0.78 | -1.24 |
| GBPUSD | London (non month-end) | post | 60 | all | 2828 | +0.20 | +0.7 | -0.56 | -1.02 |
| GBPUSD | London (non month-end) | post | 60 | pre60 USD > 0bp | 1429 | +0.01 | +0.0 | -0.75 | -1.20 |
| GBPUSD | London (non month-end) | post | 60 | pre60 USD > 3bp | 1170 | +0.20 | +0.4 | -0.56 | -1.01 |
| GBPUSD | London (non month-end) | post | 60 | pre60 USD > 5bp | 990 | -0.11 | -0.2 | -0.87 | -1.33 |
| GBPUSD | London month-end | pre | 30 | all | 137 | -1.04 | -0.7 | -1.80 | -2.25 |
| GBPUSD | London month-end | post | 30 | all | 138 | +2.47 | +2.3 | +1.71 | +1.25 |
| GBPUSD | London month-end | post | 30 | pre60 USD > 0bp | 65 | +4.30 | +2.9 | +3.55 | +3.09 |
| GBPUSD | London month-end | post | 30 | pre60 USD > 3bp | 53 | +4.31 | +2.6 | +3.55 | +3.10 |
| GBPUSD | London month-end | post | 30 | pre60 USD > 5bp | 42 | +4.58 | +2.7 | +3.82 | +3.37 |
| GBPUSD | London month-end | pre | 60 | all | 137 | -0.29 | -0.2 | -1.05 | -1.50 |
| GBPUSD | London month-end | post | 60 | all | 136 | +4.88 | +2.3 | +4.12 | +3.67 |
| GBPUSD | London month-end | post | 60 | pre60 USD > 0bp | 65 | +7.80 | +2.3 | +7.04 | +6.59 |
| GBPUSD | London month-end | post | 60 | pre60 USD > 3bp | 53 | +9.12 | +2.3 | +8.37 | +7.91 |
| GBPUSD | London month-end | post | 60 | pre60 USD > 5bp | 42 | +11.58 | +2.7 | +10.82 | +10.37 |
| USDJPY | Tokyo | pre | 30 | all | 3022 | +0.33 | +2.2 | -0.62 | -0.82 |
| USDJPY | Tokyo | post | 30 | all | 3022 | +0.39 | +2.3 | -0.56 | -0.75 |
| USDJPY | Tokyo | post | 30 | pre60 USD > 0bp | 1517 | -0.03 | -0.1 | -0.97 | -1.17 |
| USDJPY | Tokyo | post | 30 | pre60 USD > 3bp | 1020 | -0.01 | -0.0 | -0.96 | -1.15 |
| USDJPY | Tokyo | post | 30 | pre60 USD > 5bp | 763 | -0.08 | -0.2 | -1.02 | -1.21 |
| USDJPY | Tokyo | pre | 60 | all | 2969 | +0.17 | +0.8 | -0.78 | -0.98 |
| USDJPY | Tokyo | post | 60 | all | 3022 | +0.31 | +1.3 | -0.63 | -0.83 |
| USDJPY | Tokyo | post | 60 | pre60 USD > 0bp | 1517 | +0.42 | +1.2 | -0.53 | -0.73 |
| USDJPY | Tokyo | post | 60 | pre60 USD > 3bp | 1020 | +0.62 | +1.3 | -0.33 | -0.52 |
| USDJPY | Tokyo | post | 60 | pre60 USD > 5bp | 763 | +0.96 | +1.7 | +0.02 | -0.17 |
| USDJPY | ECB | pre | 30 | all | 2965 | +0.19 | +1.5 | -0.75 | -0.95 |
| USDJPY | ECB | post | 30 | all | 3021 | -0.10 | -0.5 | -1.05 | -1.25 |
| USDJPY | ECB | post | 30 | pre60 USD > 0bp | 1542 | -0.29 | -1.1 | -1.23 | -1.42 |
| USDJPY | ECB | post | 30 | pre60 USD > 3bp | 1028 | -0.58 | -1.7 | -1.53 | -1.72 |
| USDJPY | ECB | post | 30 | pre60 USD > 5bp | 743 | -0.60 | -1.5 | -1.54 | -1.73 |
| USDJPY | ECB | pre | 60 | all | 2965 | +0.35 | +1.9 | -0.60 | -0.80 |
| USDJPY | ECB | post | 60 | all | 2976 | -0.21 | -0.8 | -1.15 | -1.35 |
| USDJPY | ECB | post | 60 | pre60 USD > 0bp | 1540 | -0.40 | -1.2 | -1.34 | -1.54 |
| USDJPY | ECB | post | 60 | pre60 USD > 3bp | 1026 | -0.80 | -1.8 | -1.74 | -1.93 |
| USDJPY | ECB | post | 60 | pre60 USD > 5bp | 741 | -0.96 | -1.8 | -1.91 | -2.10 |
| USDJPY | London (non month-end) | pre | 30 | all | 2845 | +0.01 | +0.0 | -0.94 | -1.14 |
| USDJPY | London (non month-end) | post | 30 | all | 2887 | +0.04 | +0.2 | -0.91 | -1.10 |
| USDJPY | London (non month-end) | post | 30 | pre60 USD > 0bp | 1431 | +0.06 | +0.2 | -0.89 | -1.08 |
| USDJPY | London (non month-end) | post | 30 | pre60 USD > 3bp | 1120 | +0.36 | +1.2 | -0.58 | -0.77 |
| USDJPY | London (non month-end) | post | 30 | pre60 USD > 5bp | 938 | +0.48 | +1.4 | -0.47 | -0.66 |
| USDJPY | London (non month-end) | pre | 60 | all | 2845 | -0.20 | -0.7 | -1.14 | -1.34 |
| USDJPY | London (non month-end) | post | 60 | all | 2830 | +0.07 | +0.3 | -0.88 | -1.08 |
| USDJPY | London (non month-end) | post | 60 | pre60 USD > 0bp | 1422 | +0.11 | +0.4 | -0.83 | -1.03 |
| USDJPY | London (non month-end) | post | 60 | pre60 USD > 3bp | 1111 | +0.22 | +0.6 | -0.72 | -0.92 |
| USDJPY | London (non month-end) | post | 60 | pre60 USD > 5bp | 930 | +0.46 | +1.1 | -0.48 | -0.68 |
| USDJPY | London month-end | pre | 30 | all | 134 | -1.08 | -0.9 | -2.02 | -2.22 |
| USDJPY | London month-end | post | 30 | all | 137 | -1.27 | -1.5 | -2.22 | -2.42 |
| USDJPY | London month-end | post | 30 | pre60 USD > 0bp | 62 | -1.71 | -1.5 | -2.66 | -2.86 |
| USDJPY | London month-end | post | 30 | pre60 USD > 3bp | 55 | -1.89 | -1.5 | -2.84 | -3.03 |
| USDJPY | London month-end | post | 30 | pre60 USD > 5bp | 43 | -2.43 | -1.6 | -3.37 | -3.57 |
| USDJPY | London month-end | pre | 60 | all | 134 | -0.56 | -0.4 | -1.51 | -1.71 |
| USDJPY | London month-end | post | 60 | all | 134 | -1.11 | -0.8 | -2.05 | -2.25 |
| USDJPY | London month-end | post | 60 | pre60 USD > 0bp | 61 | -0.95 | -0.5 | -1.90 | -2.10 |
| USDJPY | London month-end | post | 60 | pre60 USD > 3bp | 54 | -0.21 | -0.1 | -1.15 | -1.35 |
| USDJPY | London month-end | post | 60 | pre60 USD > 5bp | 42 | -1.61 | -0.7 | -2.56 | -2.76 |

## Per pair, 2025-2026

| Pair | Fix | Leg | W | Condition | N | Gross bp | t | Net raw bp | Net retail bp |
|---|---|---|---|---|---|---|---|---|---|
| EURUSD | Tokyo | pre | 30 | all | 483 | -0.10 | -0.4 | -0.89 | -1.15 |
| EURUSD | Tokyo | post | 30 | all | 484 | +0.50 | +1.9 | -0.29 | -0.55 |
| EURUSD | Tokyo | post | 30 | pre60 USD > 0bp | 234 | +0.60 | +1.7 | -0.19 | -0.45 |
| EURUSD | Tokyo | post | 30 | pre60 USD > 3bp | 108 | -0.10 | -0.2 | -0.90 | -1.16 |
| EURUSD | Tokyo | post | 30 | pre60 USD > 5bp | 56 | -0.50 | -0.6 | -1.30 | -1.57 |
| EURUSD | Tokyo | pre | 60 | all | 483 | -0.41 | -1.2 | -1.20 | -1.46 |
| EURUSD | Tokyo | post | 60 | all | 484 | +0.78 | +2.2 | -0.01 | -0.28 |
| EURUSD | Tokyo | post | 60 | pre60 USD > 0bp | 234 | +1.07 | +2.3 | +0.28 | +0.02 |
| EURUSD | Tokyo | post | 60 | pre60 USD > 3bp | 108 | +0.48 | +0.6 | -0.32 | -0.58 |
| EURUSD | Tokyo | post | 60 | pre60 USD > 5bp | 56 | +0.06 | +0.0 | -0.74 | -1.01 |
| EURUSD | ECB | pre | 30 | all | 485 | -0.17 | -0.6 | -0.96 | -1.22 |
| EURUSD | ECB | post | 30 | all | 485 | -0.37 | -1.0 | -1.16 | -1.43 |
| EURUSD | ECB | post | 30 | pre60 USD > 0bp | 245 | -0.22 | -0.4 | -1.01 | -1.27 |
| EURUSD | ECB | post | 30 | pre60 USD > 3bp | 179 | +0.16 | +0.2 | -0.63 | -0.89 |
| EURUSD | ECB | post | 30 | pre60 USD > 5bp | 122 | -0.08 | -0.1 | -0.87 | -1.14 |
| EURUSD | ECB | pre | 60 | all | 485 | +0.28 | +0.7 | -0.51 | -0.77 |
| EURUSD | ECB | post | 60 | all | 483 | -0.72 | -1.5 | -1.51 | -1.77 |
| EURUSD | ECB | post | 60 | pre60 USD > 0bp | 243 | -0.03 | -0.0 | -0.82 | -1.09 |
| EURUSD | ECB | post | 60 | pre60 USD > 3bp | 177 | +0.43 | +0.5 | -0.35 | -0.62 |
| EURUSD | ECB | post | 60 | pre60 USD > 5bp | 120 | -0.35 | -0.3 | -1.14 | -1.41 |
| EURUSD | London (non month-end) | pre | 30 | all | 462 | +0.23 | +0.6 | -0.56 | -0.83 |
| EURUSD | London (non month-end) | post | 30 | all | 463 | +0.32 | +0.9 | -0.47 | -0.73 |
| EURUSD | London (non month-end) | post | 30 | pre60 USD > 0bp | 238 | +0.38 | +0.7 | -0.41 | -0.67 |
| EURUSD | London (non month-end) | post | 30 | pre60 USD > 3bp | 179 | +0.32 | +0.5 | -0.48 | -0.74 |
| EURUSD | London (non month-end) | post | 30 | pre60 USD > 5bp | 151 | +0.12 | +0.2 | -0.67 | -0.93 |
| EURUSD | London (non month-end) | pre | 60 | all | 462 | +0.21 | +0.4 | -0.58 | -0.84 |
| EURUSD | London (non month-end) | post | 60 | all | 463 | +0.08 | +0.2 | -0.71 | -0.97 |
| EURUSD | London (non month-end) | post | 60 | pre60 USD > 0bp | 238 | +0.40 | +0.6 | -0.38 | -0.65 |
| EURUSD | London (non month-end) | post | 60 | pre60 USD > 3bp | 179 | +0.54 | +0.7 | -0.25 | -0.51 |
| EURUSD | London (non month-end) | post | 60 | pre60 USD > 5bp | 151 | +0.38 | +0.5 | -0.41 | -0.67 |
| EURUSD | London month-end | pre | 30 | all | 22 | -1.39 | -0.5 | -2.18 | -2.44 |
| EURUSD | London month-end | post | 30 | all | 22 | +5.77 | +3.0 | +4.98 | +4.71 |
| EURUSD | London month-end | post | 30 | pre60 USD > 0bp | 10 | +6.16 | +2.2 | +5.37 | +5.10 |
| EURUSD | London month-end | post | 30 | pre60 USD > 3bp | 8 | +6.04 | +1.9 | +5.25 | +4.98 |
| EURUSD | London month-end | post | 30 | pre60 USD > 5bp | 7 | +7.20 | +2.1 | +6.41 | +6.15 |
| EURUSD | London month-end | pre | 60 | all | 22 | -1.31 | -0.5 | -2.10 | -2.36 |
| EURUSD | London month-end | post | 60 | all | 22 | +9.91 | +3.1 | +9.13 | +8.86 |
| EURUSD | London month-end | post | 60 | pre60 USD > 0bp | 10 | +14.55 | +3.4 | +13.76 | +13.50 |
| EURUSD | London month-end | post | 60 | pre60 USD > 3bp | 8 | +12.44 | +2.4 | +11.65 | +11.38 |
| EURUSD | London month-end | post | 60 | pre60 USD > 5bp | 7 | +13.12 | +2.2 | +12.33 | +12.07 |
| GBPUSD | Tokyo | pre | 30 | all | 483 | +0.01 | +0.1 | -0.74 | -1.19 |
| GBPUSD | Tokyo | post | 30 | all | 483 | +0.27 | +1.1 | -0.48 | -0.94 |
| GBPUSD | Tokyo | post | 30 | pre60 USD > 0bp | 232 | +0.51 | +1.5 | -0.24 | -0.69 |
| GBPUSD | Tokyo | post | 30 | pre60 USD > 3bp | 110 | +0.13 | +0.2 | -0.63 | -1.09 |
| GBPUSD | Tokyo | post | 30 | pre60 USD > 5bp | 52 | +0.02 | +0.0 | -0.74 | -1.20 |
| GBPUSD | Tokyo | pre | 60 | all | 483 | -0.28 | -1.0 | -1.04 | -1.49 |
| GBPUSD | Tokyo | post | 60 | all | 483 | +0.64 | +2.1 | -0.11 | -0.57 |
| GBPUSD | Tokyo | post | 60 | pre60 USD > 0bp | 232 | +1.20 | +2.9 | +0.45 | -0.01 |
| GBPUSD | Tokyo | post | 60 | pre60 USD > 3bp | 110 | +0.78 | +1.2 | +0.02 | -0.44 |
| GBPUSD | Tokyo | post | 60 | pre60 USD > 5bp | 52 | +1.82 | +1.8 | +1.05 | +0.60 |
| GBPUSD | ECB | pre | 30 | all | 484 | +0.01 | +0.0 | -0.74 | -1.19 |
| GBPUSD | ECB | post | 30 | all | 485 | -0.20 | -0.5 | -0.95 | -1.40 |
| GBPUSD | ECB | post | 30 | pre60 USD > 0bp | 257 | -0.39 | -0.8 | -1.14 | -1.59 |
| GBPUSD | ECB | post | 30 | pre60 USD > 3bp | 183 | -0.22 | -0.3 | -0.97 | -1.42 |
| GBPUSD | ECB | post | 30 | pre60 USD > 5bp | 134 | -1.04 | -1.4 | -1.79 | -2.24 |
| GBPUSD | ECB | pre | 60 | all | 484 | +0.12 | +0.3 | -0.63 | -1.08 |
| GBPUSD | ECB | post | 60 | all | 485 | -0.40 | -0.8 | -1.15 | -1.60 |
| GBPUSD | ECB | post | 60 | pre60 USD > 0bp | 257 | +0.26 | +0.4 | -0.49 | -0.94 |
| GBPUSD | ECB | post | 60 | pre60 USD > 3bp | 183 | +0.30 | +0.3 | -0.45 | -0.90 |
| GBPUSD | ECB | post | 60 | pre60 USD > 5bp | 134 | -0.51 | -0.5 | -1.27 | -1.72 |
| GBPUSD | London (non month-end) | pre | 30 | all | 463 | +0.52 | +1.3 | -0.23 | -0.68 |
| GBPUSD | London (non month-end) | post | 30 | all | 463 | +0.69 | +1.8 | -0.06 | -0.51 |
| GBPUSD | London (non month-end) | post | 30 | pre60 USD > 0bp | 240 | +0.52 | +0.9 | -0.23 | -0.68 |
| GBPUSD | London (non month-end) | post | 30 | pre60 USD > 3bp | 193 | +0.37 | +0.6 | -0.38 | -0.83 |
| GBPUSD | London (non month-end) | post | 30 | pre60 USD > 5bp | 158 | +0.44 | +0.6 | -0.32 | -0.77 |
| GBPUSD | London (non month-end) | pre | 60 | all | 463 | +0.26 | +0.4 | -0.49 | -0.94 |
| GBPUSD | London (non month-end) | post | 60 | all | 463 | +0.16 | +0.3 | -0.59 | -1.04 |
| GBPUSD | London (non month-end) | post | 60 | pre60 USD > 0bp | 240 | +0.64 | +0.9 | -0.11 | -0.57 |
| GBPUSD | London (non month-end) | post | 60 | pre60 USD > 3bp | 193 | +0.57 | +0.7 | -0.18 | -0.63 |
| GBPUSD | London (non month-end) | post | 60 | pre60 USD > 5bp | 158 | +0.02 | +0.0 | -0.73 | -1.18 |
| GBPUSD | London month-end | pre | 30 | all | 22 | -0.25 | -0.1 | -1.00 | -1.45 |
| GBPUSD | London month-end | post | 30 | all | 22 | +6.77 | +3.0 | +6.01 | +5.56 |
| GBPUSD | London month-end | post | 30 | pre60 USD > 0bp | 10 | +7.02 | +1.9 | +6.27 | +5.82 |
| GBPUSD | London month-end | post | 30 | pre60 USD > 3bp | 9 | +9.26 | +2.8 | +8.51 | +8.06 |
| GBPUSD | London month-end | post | 30 | pre60 USD > 5bp | 8 | +8.62 | +2.3 | +7.87 | +7.42 |
| GBPUSD | London month-end | pre | 60 | all | 22 | +0.90 | +0.3 | +0.14 | -0.31 |
| GBPUSD | London month-end | post | 60 | all | 22 | +10.44 | +2.1 | +9.69 | +9.24 |
| GBPUSD | London month-end | post | 60 | pre60 USD > 0bp | 10 | +12.23 | +2.3 | +11.48 | +11.03 |
| GBPUSD | London month-end | post | 60 | pre60 USD > 3bp | 9 | +15.23 | +3.0 | +14.48 | +14.03 |
| GBPUSD | London month-end | post | 60 | pre60 USD > 5bp | 8 | +16.61 | +3.0 | +15.86 | +15.41 |
| USDJPY | Tokyo | pre | 30 | all | 484 | +0.81 | +2.3 | -0.08 | -0.10 |
| USDJPY | Tokyo | post | 30 | all | 484 | +0.66 | +1.5 | -0.24 | -0.26 |
| USDJPY | Tokyo | post | 30 | pre60 USD > 0bp | 247 | +0.15 | +0.2 | -0.75 | -0.76 |
| USDJPY | Tokyo | post | 30 | pre60 USD > 3bp | 162 | +0.41 | +0.5 | -0.49 | -0.50 |
| USDJPY | Tokyo | post | 30 | pre60 USD > 5bp | 127 | +0.69 | +0.7 | -0.20 | -0.22 |
| USDJPY | Tokyo | pre | 60 | all | 484 | +0.15 | +0.3 | -0.75 | -0.76 |
| USDJPY | Tokyo | post | 60 | all | 484 | +1.42 | +2.3 | +0.52 | +0.51 |
| USDJPY | Tokyo | post | 60 | pre60 USD > 0bp | 247 | +1.85 | +1.9 | +0.96 | +0.94 |
| USDJPY | Tokyo | post | 60 | pre60 USD > 3bp | 162 | +2.80 | +2.1 | +1.90 | +1.89 |
| USDJPY | Tokyo | post | 60 | pre60 USD > 5bp | 127 | +3.63 | +2.2 | +2.73 | +2.72 |
| USDJPY | ECB | pre | 30 | all | 485 | -0.29 | -0.9 | -1.18 | -1.20 |
| USDJPY | ECB | post | 30 | all | 485 | +0.26 | +0.7 | -0.64 | -0.65 |
| USDJPY | ECB | post | 30 | pre60 USD > 0bp | 254 | +0.19 | +0.3 | -0.70 | -0.72 |
| USDJPY | ECB | post | 30 | pre60 USD > 3bp | 161 | +0.38 | +0.5 | -0.52 | -0.54 |
| USDJPY | ECB | post | 30 | pre60 USD > 5bp | 112 | +0.94 | +1.0 | +0.04 | +0.02 |
| USDJPY | ECB | pre | 60 | all | 485 | -0.46 | -0.9 | -1.36 | -1.37 |
| USDJPY | ECB | post | 60 | all | 485 | +0.29 | +0.5 | -0.61 | -0.63 |
| USDJPY | ECB | post | 60 | pre60 USD > 0bp | 254 | +0.88 | +1.2 | -0.01 | -0.03 |
| USDJPY | ECB | post | 60 | pre60 USD > 3bp | 161 | +1.20 | +1.2 | +0.31 | +0.29 |
| USDJPY | ECB | post | 60 | pre60 USD > 5bp | 112 | +1.72 | +1.3 | +0.82 | +0.80 |
| USDJPY | London (non month-end) | pre | 30 | all | 463 | -0.19 | -0.3 | -1.08 | -1.10 |
| USDJPY | London (non month-end) | post | 30 | all | 463 | -0.16 | -0.4 | -1.06 | -1.07 |
| USDJPY | London (non month-end) | post | 30 | pre60 USD > 0bp | 243 | +0.37 | +0.7 | -0.52 | -0.54 |
| USDJPY | London (non month-end) | post | 30 | pre60 USD > 3bp | 188 | +0.60 | +1.0 | -0.29 | -0.31 |
| USDJPY | London (non month-end) | post | 30 | pre60 USD > 5bp | 154 | +0.65 | +1.0 | -0.24 | -0.26 |
| USDJPY | London (non month-end) | pre | 60 | all | 463 | -0.10 | -0.1 | -0.99 | -1.01 |
| USDJPY | London (non month-end) | post | 60 | all | 463 | -1.03 | -2.0 | -1.93 | -1.95 |
| USDJPY | London (non month-end) | post | 60 | pre60 USD > 0bp | 243 | +0.28 | +0.4 | -0.62 | -0.63 |
| USDJPY | London (non month-end) | post | 60 | pre60 USD > 3bp | 188 | +0.26 | +0.3 | -0.64 | -0.65 |
| USDJPY | London (non month-end) | post | 60 | pre60 USD > 5bp | 154 | +0.43 | +0.5 | -0.47 | -0.48 |
| USDJPY | London month-end | pre | 30 | all | 22 | -0.64 | -0.3 | -1.54 | -1.55 |
| USDJPY | London month-end | post | 30 | all | 22 | -0.75 | -0.4 | -1.65 | -1.66 |
| USDJPY | London month-end | post | 30 | pre60 USD > 0bp | 9 | -1.12 | -0.7 | -2.01 | -2.03 |
| USDJPY | London month-end | post | 30 | pre60 USD > 3bp | 8 | -0.92 | -0.5 | -1.82 | -1.83 |
| USDJPY | London month-end | post | 30 | pre60 USD > 5bp | 6 | -0.64 | -0.3 | -1.53 | -1.55 |
| USDJPY | London month-end | pre | 60 | all | 22 | -3.17 | -0.9 | -4.06 | -4.08 |
| USDJPY | London month-end | post | 60 | all | 22 | -0.38 | -0.2 | -1.28 | -1.29 |
| USDJPY | London month-end | post | 60 | pre60 USD > 0bp | 9 | -1.69 | -0.5 | -2.59 | -2.60 |
| USDJPY | London month-end | post | 60 | pre60 USD > 3bp | 8 | -2.84 | -0.8 | -3.73 | -3.75 |
| USDJPY | London month-end | post | 60 | pre60 USD > 5bp | 6 | -5.22 | -1.3 | -6.12 | -6.14 |
