# SweepRB_EA – Python simulation backtest

MT5 can't run here, so this folder re-implements `SweepRB_EA.mq5` in Python and
backtests it on free historical 1-minute data. It is a **simulation**, not an MT5
Strategy Tester run. Treat it as a strong first filter, and still confirm in MT5
("Every tick based on real ticks") before going near a demo or live account.

## Run it

```bash
cd backtest
python3 -m venv venv && ./venv/bin/pip install -r requirements.txt
./fetch_data.sh                    # ~10 min, downloads into backtest/data/ (git-ignored)
./venv/bin/python run_all.py       # ~2 min, writes results/
```

One config from Python:

```python
from sweeprb import run, metrics, Params, ASIA, NY
trades, funnel = run("XAUUSD", Params(preset=NY, break_even=False))
print(metrics(trades))
```

Symbols: `EURUSD`, `XAUUSD`, `NAS100`, `BTCUSD` (+ `GBPUSD`, `US500`, `ETHUSD` for SMT).

## Round 2: diagnostics + FX fix study (see `FINDINGS_ROUND2.md`)

```bash
./venv/bin/python diagnostics.py   # ~8 min: round-number, relative-volume, random/opposite/Turtle Soup benchmarks
./venv/bin/python diag_extra.py    # ~4 min: market-entry random benchmark + half splits of any >=0R cell
./venv/bin/python fxfix.py         # ~30 s: Tokyo / ECB / London fix legs, 2015-2026
```
Outputs: `results/DIAGNOSTICS.md`, `results/FXFIX.md`, `results/diag_*.csv`, `results/fxfix_summary.csv`, SVG charts.

## Files
- `sweeprb.py` – line-by-line port of the EA logic + the backtest engine
- `data.py` – loaders, NY-time conversion, 5m/15m resampling
- `run_all.py` – runs every configuration, writes `results/`
- `fetch_data.sh` – downloads the data (also USDJPY and 2015-2024 FX history for the fix study)
- `diagnostics.py`, `diag_extra.py` – SweepRB diagnostics (round numbers, relative volume, benchmarks)
- `fxfix.py` – FX fix reversal study
- `RESULTS.md` – summary of findings; `results/RESULTS_TABLES.md` – every table
  (monthly breakdown, half-period split, parameter variants, signal funnel)
- `results/summary.csv`, `results/equity_curves.svg`

## Data
| Symbol | Source | Notes |
|---|---|---|
| EURUSD, GBPUSD, XAUUSD, NAS100 (HistData `NSXUSD`), US500 (`SPXUSD`) | HistData.com free M1 ASCII | bid prices; timestamps are EST with **no DST** (fixed UTC-5) and are converted UTC → America/New_York |
| BTCUSD, ETHUSD | Binance public spot klines (data.binance.vision), BTCUSDT / ETHUSDT 1m | UTC → America/New_York |

Dukascopy was tried first but refused downloads (HTTP 403/429/503) from this machine.

## How the simulation maps to the EA
- Time axis is New York wall-clock time (DST-aware). That equals the EA's
  `server time − InpServerToNY` when the broker is always NY+7 (the default `7`).
- `GetSession`, `RangeHL`, `HTFZone` (FVG / iFVG / OB with ATR(14)), `SMT`,
  `Confluence`, `Place`, `LotsForRisk`, `ManagePending`, `ManageOpen` are ported with
  the EA's default inputs: Asia preset, max 2 trades/session, MinWick 40%, entry at
  body edge, pending expiry 6 × 5m bars, SL buffer 20 points (+ spread on sells),
  HTF lookback 96 (+3) 15m bars, OB displacement 1 × ATR, risk 1%, TP 2R,
  break-even at 1R **on** (EA default), no flatten at window end, SMT off.
- Signals run once per new 5m bar on the last closed 5m bar; confluence uses closed
  15m bars only – same as the EA.
- Order / position management (fills, SL, TP, break-even, pending expiry, the
  "price ran to TP before filling → delete" rule, window-end delete) runs on **1-minute
  bars** as a stand-in for ticks.
- Lots are rounded down to 0.01 and sized from balance, like `LotsForRisk`.

### Fill rules (conservative)
- Prices are bid; ask = bid + constant spread. Buy limits fill when ask ≤ entry,
  sell SL triggers when ask ≥ SL, etc., as in MT5.
- If SL and TP (or SL and fill) happen inside the same 1-minute bar, the SL is assumed
  to be hit first.
- If a limit fills and the TP level is also touched in the same minute, the trade is
  assumed **not** to have happened (the EA would have deleted the order if TP came first).
- If break-even triggers and price is back at entry in the same minute, it's a 0R exit.
- Gaps through SL fill at the (worse) open price.
- `Params(pessimistic=False)` flips all of these to the optimistic side so you can see
  the bound. It barely changes the result.

### Costs (constant all-in spread)
EURUSD 1.2 pips, GBPUSD 1.5 pips, XAUUSD $0.30, NAS100 1.5 pts, US500 0.5 pts,
BTCUSD $20, ETHUSD $2. No swap, no extra slippage on stops (other than gaps).
`spread_mult` scales these (0 and 2× are in the variants).

### Known simplifications
- No real tick data and no variable spread (news, rollover spikes at 17:00 NY are not modelled).
- `_Point` assumptions: EURUSD 0.00001, XAUUSD 0.01, NAS100 0.01, BTC 0.01. The 20-point
  SL buffer therefore means 2 pips / $0.20 / 0.2 index pts / $0.20 – your broker's
  digits may differ.
- HistData NAS100/US500 are CFD-style continuous quotes, not your broker's feed.
- Broker stop-level / freeze-level checks are treated as 0.
