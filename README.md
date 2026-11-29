# Coin

Free MT5 trading bot: **SweepRB_EA.mq5**: session liquidity sweep + 5m rejection block entry, filtered by 15m confluence (FVG / iFVG / order block / SMT).

## Strategy
- **Asia preset:** range 09:30–20:00 NY, entries 20:00–03:00 NY
- **NY preset:** London range 02:00–05:00 NY, entries 09:45–12:00 NY
- Entry: 5m candle wicks past the range high/low and closes back inside, and the wick overlaps a 15m FVG, iFVG or strong OB (or SMT vs. a second symbol)
- Limit order on the retrace into the wick, SL beyond the wick, TP at 2R (or opposite side of the range)
- 1% risk per trade, max 2 trades per session, optional break-even at 1R

## Install
1. MT5 → File → Open Data Folder → `MQL5/Experts` → copy `SweepRB_EA.mq5` there
2. Open in MetaEditor (F4) → Compile (F7)
3. Drag the EA onto a chart and enable Algo Trading
4. Set `InpServerToNY` (broker server time minus NY time; usually 7)

## Test first
Strategy Tester → "Every tick based on real ticks", 6–12 months, then demo before any live or prop account. Check your prop firm's rules on EAs.
