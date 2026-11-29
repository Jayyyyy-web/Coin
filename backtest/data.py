"""Data loading for the SweepRB backtest.

All bars are converted to New York *wall-clock* time (DST-aware) and stored as
naive int64 seconds ("NY-wall epoch").  This mirrors what the EA does: it works
in broker server time minus InpServerToNY, i.e. NY wall-clock time, assuming the
broker server is always NY+7 (the GMT+2/GMT+3 "New York close" convention).

Sources
- HistData.com free 1-minute ASCII bars (bid). Timestamps are EST *without* DST
  (fixed UTC-5).  Symbols: EURUSD, GBPUSD, XAUUSD, NSXUSD (Nasdaq 100), SPXUSD.
- Binance public spot klines (data.binance.vision), 1-minute, UTC.  2025+ files
  use microsecond timestamps.
"""
import glob
import os

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.environ.get("SRB_DATA", os.path.join(HERE, "data"))


def _to_ny_wall(utc_index: pd.DatetimeIndex) -> np.ndarray:
    ny = utc_index.tz_convert("America/New_York").tz_localize(None)
    return ny.values.astype("datetime64[s]").astype(np.int64)


def load_histdata(sym: str) -> pd.DataFrame:
    files = sorted(glob.glob(os.path.join(DATA, "histdata", "csv", f"DAT_ASCII_{sym}_M1_*.csv")))
    if not files:
        raise FileNotFoundError(f"no HistData files for {sym}; run fetch_data.sh")
    dfs = [pd.read_csv(f, sep=";", header=None, names=["t", "o", "h", "l", "c", "v"]) for f in files]
    df = pd.concat(dfs, ignore_index=True)
    t = pd.to_datetime(df["t"], format="%Y%m%d %H%M%S")
    utc = pd.DatetimeIndex(t + pd.Timedelta(hours=5)).tz_localize("UTC")   # EST (UTC-5, no DST) -> UTC
    out = pd.DataFrame({"t": _to_ny_wall(utc), "o": df.o, "h": df.h, "l": df.l, "c": df.c})
    return out.drop_duplicates("t").sort_values("t").reset_index(drop=True)


def load_histdata_utc(sym: str, years=None) -> pd.DataFrame:
    """HistData M1 with true UTC epoch seconds (for the FX-fix study). years: iterable of ints to keep."""
    files = sorted(glob.glob(os.path.join(DATA, "histdata", "csv", f"DAT_ASCII_{sym}_M1_*.csv")) +
                   glob.glob(os.path.join(DATA, "histdata", "csv_long", f"DAT_ASCII_{sym}_M1_*.csv")))
    if years is not None:
        files = [f for f in files if int(os.path.basename(f).split("_")[-1][:4]) in set(years)]
    if not files:
        raise FileNotFoundError(f"no HistData files for {sym}; run fetch_data.sh")
    df = pd.concat([pd.read_csv(f, sep=";", header=None, names=["t", "o", "h", "l", "c", "v"]) for f in files],
                   ignore_index=True)
    t = pd.to_datetime(df["t"], format="%Y%m%d %H%M%S") + pd.Timedelta(hours=5)   # EST(no DST) -> UTC
    out = pd.DataFrame({"t": t.values.astype("datetime64[s]").astype(np.int64), "o": df.o, "c": df.c})
    return out.drop_duplicates("t").sort_values("t").reset_index(drop=True)


def load_binance(sym: str) -> pd.DataFrame:
    files = sorted(glob.glob(os.path.join(DATA, "binance", f"{sym}-1m-*.csv")))
    if not files:
        raise FileNotFoundError(f"no Binance files for {sym}; run fetch_data.sh")
    dfs = []
    for f in files:
        d = pd.read_csv(f, header=None, usecols=[0, 1, 2, 3, 4, 5], names=["t", "o", "h", "l", "c", "v"])
        if not np.issubdtype(d["t"].dtype, np.number):      # header row in some files
            d = d[pd.to_numeric(d["t"], errors="coerce").notna()].astype(float)
        ts = d["t"].astype(np.int64)
        unit = np.where(ts > 1e14, 1_000_000, 1_000)            # us (2025+) or ms
        sec = ts // unit
        d["t"] = sec
        dfs.append(d)
    df = pd.concat(dfs, ignore_index=True)
    utc = pd.DatetimeIndex(pd.to_datetime(df["t"], unit="s")).tz_localize("UTC")
    out = pd.DataFrame({"t": _to_ny_wall(utc), "o": df.o, "h": df.h, "l": df.l, "c": df.c, "v": df.v})
    return out.drop_duplicates("t").sort_values("t").reset_index(drop=True)


def resample(m1: pd.DataFrame, sec: int) -> pd.DataFrame:
    """Aggregate 1m bars into `sec`-second bars keyed by bar open time (like MT5)."""
    b = (m1["t"].values // sec) * sec
    g = m1.groupby(b, sort=True)
    return pd.DataFrame({"t": g["t"].first().index.values, "o": g["o"].first().values,
                         "h": g["h"].max().values, "l": g["l"].min().values,
                         "c": g["c"].last().values})


def load_histdata_long(sym: str) -> pd.DataFrame:
    """csv/ + csv_long/ (2015-2026), NY wall time. Used only by round-3 long-history checks."""
    files = sorted(glob.glob(os.path.join(DATA, "histdata", "csv", f"DAT_ASCII_{sym}_M1_*.csv")) +
                   glob.glob(os.path.join(DATA, "histdata", "csv_long", f"DAT_ASCII_{sym}_M1_*.csv")))
    df = pd.concat([pd.read_csv(f, sep=";", header=None, names=["t", "o", "h", "l", "c", "v"]) for f in files],
                   ignore_index=True)
    t = pd.to_datetime(df["t"], format="%Y%m%d %H%M%S")
    utc = pd.DatetimeIndex(t + pd.Timedelta(hours=5)).tz_localize("UTC")
    out = pd.DataFrame({"t": _to_ny_wall(utc), "o": df.o, "h": df.h, "l": df.l, "c": df.c})
    return out.drop_duplicates("t").sort_values("t").reset_index(drop=True)


def load_binance_long(sym: str) -> pd.DataFrame:
    """data/binance/long (2021-2024) + data/binance (2025-2026)."""
    a = load_binance(sym)
    files = sorted(glob.glob(os.path.join(DATA, "binance", "long", f"{sym}-1m-*.csv")))
    dfs = []
    for f in files:
        d = pd.read_csv(f, header=None, usecols=[0, 1, 2, 3, 4, 5], names=["t", "o", "h", "l", "c", "v"])
        ts = d["t"].astype(np.int64)
        d["t"] = ts // np.where(ts > 1e14, 1_000_000, 1_000)
        dfs.append(d)
    b = pd.concat(dfs, ignore_index=True)
    utc = pd.DatetimeIndex(pd.to_datetime(b["t"], unit="s")).tz_localize("UTC")
    b = pd.DataFrame({"t": _to_ny_wall(utc), "o": b.o, "h": b.h, "l": b.l, "c": b.c, "v": b.v})
    return pd.concat([b, a], ignore_index=True).drop_duplicates("t").sort_values("t").reset_index(drop=True)


LOADERS = {
    "EURUSD": lambda: load_histdata("EURUSD"),
    "GBPUSD": lambda: load_histdata("GBPUSD"),
    "XAUUSD": lambda: load_histdata("XAUUSD"),
    "NAS100": lambda: load_histdata("NSXUSD"),
    "US500":  lambda: load_histdata("SPXUSD"),
    "BTCUSD": lambda: load_binance("BTCUSDT"),
    "ETHUSD": lambda: load_binance("ETHUSDT"),
    "XAUUSD_LONG": lambda: load_histdata_long("XAUUSD"),
    "NAS100_LONG": lambda: load_histdata_long("NSXUSD"),
    "EURUSD_LONG": lambda: load_histdata_long("EURUSD"),
    "BTCUSD_LONG": lambda: load_binance_long("BTCUSDT"),
}

_cache = {}


def load(sym: str) -> pd.DataFrame:
    if sym not in _cache:
        _cache[sym] = LOADERS[sym]()
    return _cache[sym]
