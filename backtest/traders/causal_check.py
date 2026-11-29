"""Strict causality audit (future-perturbation test): for a sample of orders, replace every bar from the
order's activation bar onward with a DIFFERENT random continuation, rebuild the strategy and confirm the
identical order (side, stop, limit price, target) is still produced. Run on synthetic random-walk data."""
import sys
import numpy as np, pandas as pd
import common as C, strategies as S

rng = np.random.default_rng(5)
N = 400 * 1440; sub = 6
lp = np.cumsum(rng.standard_normal(N * sub) * (0.0004 / np.sqrt(sub))).reshape(N, sub)
start = np.r_[0.0, lp[:-1, -1]]
m1 = {"t": pd.Timestamp("2016-01-04").value // 10**9 + np.arange(N) * 60, "o": 100 * np.exp(start),
      "c": 100 * np.exp(lp[:, -1]), "h": 100 * np.exp(np.maximum(lp.max(1), start)),
      "l": 100 * np.exp(np.minimum(lp.min(1), start))}
sp = np.zeros(N)
names = sys.argv[1:] or list(S.STRATEGIES)
for name in names:
    fn = S.STRATEGIES[name][0]
    full = fn(S.Ctx("BTCUSD", m1, sp))
    if not full:
        print(name, "no orders"); continue
    samp = [full[i] for i in sorted(set(np.linspace(len(full) // 10, len(full) - 2, 12).astype(int)))]
    bad = 0
    for o in samp:
        a = o["act"]
        r2 = np.random.default_rng(a)
        lp2 = lp.copy()
        lp2[a:] = lp[a - 1, -1] + np.cumsum(r2.standard_normal((N - a) * sub) * (0.0004 / np.sqrt(sub))).reshape(N - a, sub)
        st2 = np.r_[0.0, lp2[:-1, -1]]
        mt = {"t": m1["t"], "o": 100 * np.exp(st2), "c": 100 * np.exp(lp2[:, -1]),
              "h": 100 * np.exp(np.maximum(lp2.max(1), st2)), "l": 100 * np.exp(np.minimum(lp2.min(1), st2))}
        got = fn(S.Ctx("BTCUSD", mt, sp))
        match = [g for g in got if g["side"] == o["side"] and g["act"] == a and abs(g["sl"] - o["sl"]) < 1e-9 and
                 (np.isnan(o.get("tp", np.nan)) or abs(g.get("tp", np.nan) - o["tp"]) < 1e-9) and
                 (("price" not in o) or abs(g.get("price", np.nan) - o["price"]) < 1e-9 or np.isnan(o["price"]))]
        if not match:
            bad += 1
    print(f"{name:26s} sampled={len(samp)} changed by future data={bad}", flush=True)
