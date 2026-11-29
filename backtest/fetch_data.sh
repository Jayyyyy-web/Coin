#!/usr/bin/env bash
# Downloads the free 1-minute data used by the backtest into ../data
#  - HistData.com M1 ASCII (bid, EST no-DST timestamps): EURUSD GBPUSD XAUUSD NSXUSD SPXUSD
#  - Binance public spot klines 1m (UTC): BTCUSDT ETHUSDT
# Usage: ./fetch_data.sh            (≈ 2025-01 .. 2026-11, takes ~10 min)
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p data/histdata/csv data/histdata/csv_long data/binance

hd() {   # hd PAIR PERIOD [DESTDIR]   (PERIOD = YYYY for a full past year, YYYYMM for a month)
  local pair=$1 per=$2 lp url html tk d dm
  lp=$(echo "$pair" | tr 'A-Z' 'a-z')
  if [ ${#per} -eq 4 ]; then url="https://www.histdata.com/download-free-forex-historical-data/?/ascii/1-minute-bar-quotes/$lp/$per"
  else url="https://www.histdata.com/download-free-forex-historical-data/?/ascii/1-minute-bar-quotes/$lp/${per:0:4}/$((10#${per:4:2}))"; fi
  html=$(curl -s -c /tmp/hd_ck -A "Mozilla/5.0" "$url")
  tk=$(echo "$html" | grep -oE 'name="tk" id="tk" value="[^"]+"' | head -1 | sed 's/.*value="//;s/"//')
  d=$(echo "$html"  | grep -oE 'name="date" id="date" value="[^"]+"' | head -1 | sed 's/.*value="//;s/"//')
  dm=$(echo "$html" | grep -oE 'name="datemonth" id="datemonth" value="[^"]+"' | head -1 | sed 's/.*value="//;s/"//')
  [ -z "$tk" ] && { echo "skip $pair $per (no token, not published yet?)"; return; }
  curl -s -b /tmp/hd_ck -A "Mozilla/5.0" -e "$url" -X POST https://www.histdata.com/get.php \
       -d "tk=$tk&date=$d&datemonth=$dm&platform=ASCII&timeframe=M1&fxpair=$pair" -o "data/histdata/${pair}_${per}.zip"
  dest=${3:-csv}
  unzip -oq "data/histdata/${pair}_${per}.zip" '*.csv' -d data/histdata/$dest || echo "bad zip $pair $per (retry)"
  sleep 1
}

for p in EURUSD GBPUSD XAUUSD NSXUSD SPXUSD USDJPY; do
  hd $p 2025
  for m in 01 02 03 04 05 06 07 08 09 10 11; do hd $p 2026$m; done
done

# long history (kept in csv_long/ so the round-1 SweepRB backtest stays 2025-2026)
# FX-fix study: EURUSD GBPUSD USDJPY; round 3 (noise area, continuation OOS): NSXUSD SPXUSD XAUUSD
for p in EURUSD GBPUSD USDJPY NSXUSD SPXUSD XAUUSD; do
  for y in 2015 2016 2017 2018 2019 2020 2021 2022 2023 2024; do hd $p $y csv_long; done
done

for s in BTCUSDT ETHUSDT; do
  for ym in 2025-{01..12} 2026-{01..10}; do
    f=$s-1m-$ym.zip
    [ -f data/binance/$f ] || curl -sf -o data/binance/$f https://data.binance.vision/data/spot/monthly/klines/$s/1m/$f || echo "fail $f"
    unzip -oq data/binance/$f -d data/binance || true
  done
done
# round 3: BTCUSDT 2021-2024 into data/binance/long (used only by the *_LONG loaders)
mkdir -p data/binance/long
for ym in 202{1,2,3,4}-{01..12}; do
  f=BTCUSDT-1m-$ym.zip
  [ -s data/binance/long/$f ] || curl -sf -m 60 -o data/binance/long/$f https://data.binance.vision/data/spot/monthly/klines/BTCUSDT/1m/$f || echo "fail $f"
  unzip -oq data/binance/long/$f -d data/binance/long || true
done
echo "done"
