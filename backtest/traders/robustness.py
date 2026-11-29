"""Stress tests for the best-looking strategy x market pairs.
  base     : as in the scorecard
  cost2x   : spread doubled (stands in for stop slippage / worse broker)
  delay5   : entry 5 minutes later than the signal (market order at that bar's open)
  flip     : opposite direction, same stop distance and target in R (a real edge should lose here)
"""
import numpy as np, pandas as pd
import common as C, strategies as S

PAIRS = [("Connors RSI(2)", "US500"), ("Connors RSI(2)", "NAS100"), ("Ali Khan DRT", "EURUSD"), ("Ali Khan DRT", "US500"),
         ("Qullamaggie breakout", "US500"), ("Qullamaggie breakout", "NAS100"), ("Qullamaggie breakout", "BTCUSD"),
         ("Casper SMC OB", "XAUUSD"), ("Casper SMC OB", "BTCUSD")]
rows = []; cache = {}
for strat, sym in PAIRS:
    if sym not in cache:
        m1 = C.load_m1(sym); sp = C.spread_arr(sym, m1["c"]); cache = {sym: (m1, sp, S.Ctx(sym, m1, sp))}
    m1, sp, ctx = cache[sym]
    base = S.STRATEGIES[strat][0](ctx)

    def run(rs, spm=1.0):
        res = C.run_orders(m1, sp * spm, C.make_orders(rs))
        y = C.year_of(res.t.values)
        return dict(trades=len(res), avgR=res.R.mean(), is_=res.R[y <= 2020].mean(), oos=res.R[y >= 2021].mean())
    out = {"base": run(base), "cost2x": run(base, 2.0)}
    d5 = [dict(r, act=r["act"] + 5, otype=0, expiry=r["act"] + 5) if r.get("otype", 0) == 0 else dict(r, act=r["act"] + 5)
          for r in base]
    out["delay5"] = run(d5)
    fl = []
    for r in base:
        e = m1["o"][r["act"]] if r.get("otype", 0) == 0 else r["price"]
        risk = abs(e - r["sl"]); s = -r["side"]
        tpR = abs(r["tp"] - e) / risk if risk > 0 and not np.isnan(r.get("tp", np.nan)) else np.nan
        fl.append(dict(r, side=s, sl=e - s * risk, tp=(e + s * tpR * risk) if np.isfinite(tpR) else np.nan,
                       otype=0, expiry=r["act"]) if r.get("otype", 0) == 0 else
                  dict(r, side=s, otype=2, sl=e - s * risk, tp=(e + s * tpR * risk) if np.isfinite(tpR) else np.nan))
    out["flip"] = run(fl)
    for k, v in out.items():
        rows.append(dict(strategy=strat, symbol=sym, test=k, **v))
    print(strat, sym, {k: (v["trades"], round(v["avgR"], 3), round(v["is_"], 3), round(v["oos"], 3)) for k, v in out.items()}, flush=True)
pd.DataFrame(rows).to_csv("../results/traders/robustness.csv", index=False)
