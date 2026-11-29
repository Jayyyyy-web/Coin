"""FX fix reversal study (Krohn, Mueller & Whelan; Bank of Canada SWP 2021-48).

USD tends to appreciate into the Tokyo (09:55 JST), ECB (14:15 Frankfurt) and London WMR (16:00 London)
fixes and to depreciate afterwards.  Legs (pure time-based, no stop / target):
  pre-fix : long USD from F-W to F
  post-fix: short USD from F+d to F+d+W  (d = 1 min, 3 min for WMR so we start after its 5-min window),
            optionally only when the USD rose more than `thr` bp over the 60 min before the fix.
Prices: 1m bar OPEN at the timestamp (first bar within 3 minutes), HistData M1 bid.
Costs (round trip, in bp of notional): gross / raw-spread ECN (spread + $7 per lot) / retail spread.
Month-end London fixes (last weekday of the month) are reported separately.
"""
import os
from zoneinfo import ZoneInfo
from datetime import datetime, date, timedelta, timezone

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from data import load_histdata_utc

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")
PNG_DIR = os.environ.get("SRB_PNG_DIR", OUT)
PAIRS = {"EURUSD": dict(pip=1e-4, usd_base=False, raw_spread=0.2, retail=1.2),
         "GBPUSD": dict(pip=1e-4, usd_base=False, raw_spread=0.3, retail=1.6),
         "USDJPY": dict(pip=1e-2, usd_base=True, raw_spread=0.3, retail=1.4)}
COMMISSION_PER_LOT = 7.0          # USD per 100k base, round trip
FIXES = {"Tokyo": ("Asia/Tokyo", 9, 55, 1), "ECB": ("Europe/Berlin", 14, 15, 1),
         "London": ("Europe/London", 16, 0, 3)}
WINDOWS = (30, 60)
THRESHOLDS = (None, 0.0, 3.0, 5.0)


def fix_times(d0, d1):
    rows = []
    d = d0
    while d <= d1:
        if d.weekday() < 5:
            nxt = d + timedelta(days=1)
            while nxt.weekday() >= 5:
                nxt += timedelta(days=1)
            month_end = nxt.month != d.month
            for name, (tz, hh, mm, delay) in FIXES.items():
                F = datetime(d.year, d.month, d.day, hh, mm, tzinfo=ZoneInfo(tz))
                rows.append(dict(date=d, fix=name, F=int(F.timestamp()), delay=delay, month_end=month_end))
        d += timedelta(days=1)
    return pd.DataFrame(rows)


def price_at(t_arr, o_arr, ts):
    i = np.searchsorted(t_arr, ts, "left")
    i = np.minimum(i, len(t_arr) - 1)
    ok = (t_arr[i] >= ts) & (t_arr[i] - ts <= 180)
    return np.where(ok, o_arr[i], np.nan)


def costs_bp(pair, px):
    c = PAIRS[pair]
    base_usd = 1.0 if c["usd_base"] else px
    comm_bp = COMMISSION_PER_LOT / (100_000 * base_usd) * 1e4
    raw = c["raw_spread"] * c["pip"] / px * 1e4 + comm_bp
    retail = c["retail"] * c["pip"] / px * 1e4
    return raw, retail


def events(pair):
    df = load_histdata_utc(pair)
    t, o = df.t.values, df.o.values
    d0 = datetime.fromtimestamp(int(t[0]), timezone.utc).date(); d1 = datetime.fromtimestamp(int(t[-1]), timezone.utc).date()
    ft = fix_times(d0, d1)
    F = ft.F.values; dl = ft.delay.values * 60
    sgn = 1.0 if PAIRS[pair]["usd_base"] else -1.0
    p_m60 = price_at(t, o, F - 3600)
    out = ft.copy()
    out["pair"] = pair
    pF = price_at(t, o, F)
    out["pre60_usd_bp"] = sgn * (pF / p_m60 - 1) * 1e4
    for W in WINDOWS:
        p0 = price_at(t, o, F - W * 60)
        out[f"pre{W}"] = sgn * (pF / p0 - 1) * 1e4                     # long USD
        a = price_at(t, o, F + dl); b = price_at(t, o, F + dl + W * 60)
        out[f"post{W}"] = -sgn * (b / a - 1) * 1e4                     # short USD
    raw, ret = costs_bp(pair, pF)
    out["cost_raw"] = raw; out["cost_retail"] = ret
    return out


def st(x):
    x = np.asarray(x, float); x = x[np.isfinite(x)]
    n = len(x)
    if n < 5:
        return dict(n=n, mean=np.nan, t=np.nan, hit=np.nan)
    return dict(n=n, mean=x.mean(), t=x.mean() / (x.std(ddof=1) / np.sqrt(n)), hit=(x > 0).mean() * 100)


def main():
    E = pd.concat([events(p) for p in PAIRS], ignore_index=True)
    E["year"] = pd.to_datetime(E.date).dt.year
    # USD basket: average the three pairs per event
    num = [c for c in E.columns if c.startswith(("pre", "post", "cost"))]
    B = E.groupby(["date", "fix", "month_end", "year"], as_index=False)[num].mean()
    B = B[E.groupby(["date", "fix"]).size().values == 3] if False else B
    B["pair"] = "USD basket (3 pairs)"
    E = pd.concat([E, B], ignore_index=True)
    E.to_csv(os.path.join(OUT, "fxfix_events.csv.gz"), index=False, compression="gzip")
    y0, y1 = int(E.year.min()), int(E.year.max())
    mid = 2021 if y0 <= 2016 else (y0 + y1 + 1) // 2

    rows = []
    groups = {"Tokyo": (E.fix == "Tokyo"), "ECB": (E.fix == "ECB"),
              "London (non month-end)": (E.fix == "London") & ~E.month_end,
              "London month-end": (E.fix == "London") & E.month_end}
    periods = {f"{y0}-{y1}": E.year >= 0, "2025-2026": E.year >= 2025,
               f"{y0}-{mid-1}": E.year < mid, f"{mid}-{y1}": E.year >= mid}
    for pair in list(PAIRS) + ["USD basket (3 pairs)"]:
        for gname, gm in groups.items():
            for pname, pm in periods.items():
                sel = E[(E.pair == pair) & gm & pm]
                for W in WINDOWS:
                    legs = [("pre", f"pre{W}", None)] + [("post", f"post{W}", th) for th in THRESHOLDS]
                    for leg, col, th in legs:
                        s = sel if th is None else sel[sel.pre60_usd_bp > th]
                        g = st(s[col]); r = st(s[col] - s.cost_raw); rt = st(s[col] - s.cost_retail)
                        rows.append(dict(pair=pair, fix=gname, period=pname, leg=leg, W=W,
                                         cond="all" if th is None else f"pre60 USD > {th:g}bp",
                                         n=g["n"], gross_bp=g["mean"], gross_t=g["t"], hit=g["hit"],
                                         raw_bp=r["mean"], raw_t=r["t"], retail_bp=rt["mean"],
                                         cost_raw_bp=s.cost_raw.mean(), cost_retail_bp=s.cost_retail.mean()))
    R = pd.DataFrame(rows)
    R.to_csv(os.path.join(OUT, "fxfix_summary.csv"), index=False)

    f = lambda v, d=2: "–" if pd.isna(v) else f"{v:+.{d}f}"
    L = ["# FX fix reversal study", "",
         f"Data: HistData M1 (bid) EURUSD, GBPUSD, USDJPY, {y0}-01 → {E.date.max()}. Fix times converted with tz "
         "rules (Tokyo 09:55 JST, ECB 14:15 Europe/Berlin, WMR 16:00 Europe/London), so DST is handled.",
         "Returns are in basis points of notional per trade (1 bp ≈ 1 pip on EURUSD at 1.00).",
         f"Costs per round trip: raw-spread ECN = {', '.join(f'{p} {c['raw_spread']} pip' for p, c in PAIRS.items())} + $7/lot; "
         f"retail = {', '.join(f'{p} {c['retail']} pip' for p, c in PAIRS.items())}. "
         "USD basket = equal-weight average of the 3 pairs (costs averaged too).", ""]
    L += ["## Headline: USD basket, every period", "",
          "| Fix | Period | Leg | W (min) | Condition | N | Gross bp | t | Hit % | Net raw bp | t (raw) | Net retail bp |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for _, x in R[(R.pair == "USD basket (3 pairs)") & ((R.leg == "pre") | R.cond.isin(["all", "pre60 USD > 3bp"]))].iterrows():
        L.append(f"| {x.fix} | {x.period} | {x.leg} | {x.W} | {x.cond} | {x.n} | {f(x.gross_bp)} | {f(x.gross_t,1)} | "
                 f"{x.hit:.0f} | {f(x.raw_bp)} | {f(x.raw_t,1)} | {f(x.retail_bp)} |")
    L += ["", "## Per pair, full period", "",
          "| Pair | Fix | Leg | W | Condition | N | Gross bp | t | Net raw bp | Net retail bp |", "|---|---|---|---|---|---|---|---|---|---|"]
    for _, x in R[(R.pair != "USD basket (3 pairs)") & (R.period == f"{y0}-{y1}")].iterrows():
        L.append(f"| {x.pair} | {x.fix} | {x.leg} | {x.W} | {x.cond} | {x.n} | {f(x.gross_bp)} | {f(x.gross_t,1)} | "
                 f"{f(x.raw_bp)} | {f(x.retail_bp)} |")
    L += ["", "## Per pair, 2025-2026", "",
          "| Pair | Fix | Leg | W | Condition | N | Gross bp | t | Net raw bp | Net retail bp |", "|---|---|---|---|---|---|---|---|---|---|"]
    for _, x in R[(R.pair != "USD basket (3 pairs)") & (R.period == "2025-2026")].iterrows():
        L.append(f"| {x.pair} | {x.fix} | {x.leg} | {x.W} | {x.cond} | {x.n} | {f(x.gross_bp)} | {f(x.gross_t,1)} | "
                 f"{f(x.raw_bp)} | {f(x.retail_bp)} |")
    open(os.path.join(OUT, "FXFIX.md"), "w").write("\n".join(L) + "\n")

    # cumulative net-of-raw-cost bp, basket, W=30
    fig, axes = plt.subplots(1, 2, figsize=(15, 5.5), sharey=False)
    Bk = E[E.pair == "USD basket (3 pairs)"].sort_values("date")
    for ax, leg in zip(axes, ("pre30", "post30")):
        for gname, gm in groups.items():
            s = Bk[gm.loc[Bk.index]]
            v = (s[leg] - s.cost_raw).fillna(0).cumsum()
            g = s[leg].fillna(0).cumsum()
            ln, = ax.plot(pd.to_datetime(s.date), v, label=f"{gname} net (raw cost)")
            ax.plot(pd.to_datetime(s.date), g, ls=":", color=ln.get_color(), lw=1, label=f"{gname} gross")
        ax.axhline(0, color="k", lw=0.7)
        ax.set_title(("Pre-fix: long USD 30 min into the fix" if leg == "pre30" else
                      "Post-fix: short USD 30 min after the fix") + " – USD basket, cumulative bp")
        ax.legend(fontsize=7); ax.grid(alpha=0.3)
    fig.tight_layout(); fig.savefig(os.path.join(PNG_DIR, "fxfix_cumulative.png"), dpi=110)
    fig.savefig(os.path.join(OUT, "fxfix_cumulative.svg")); plt.close(fig)
    # month-end London post-fix reversal, per pair, cumulative net of raw cost
    fig, ax = plt.subplots(figsize=(11, 5))
    for pair in list(PAIRS) + ["USD basket (3 pairs)"]:
        for W, ls in ((30, "--"), (60, "-")):
            s = E[(E.pair == pair) & (E.fix == "London") & E.month_end].sort_values("date")
            ax.plot(pd.to_datetime(s.date), (s[f"post{W}"] - s.cost_raw).fillna(0).cumsum(), ls=ls,
                    label=f"{pair} post {W}m")
    ax.axhline(0, color="k", lw=0.7); ax.grid(alpha=0.3); ax.legend(fontsize=7, ncol=2)
    ax.set_title("Month-end London 4pm fix: short USD after the fix, cumulative bp net of raw-spread cost")
    fig.tight_layout(); fig.savefig(os.path.join(PNG_DIR, "fxfix_month_end.png"), dpi=110)
    fig.savefig(os.path.join(OUT, "fxfix_month_end.svg")); plt.close(fig)
    print("done")


if __name__ == "__main__":
    main()
