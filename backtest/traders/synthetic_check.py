"""Null test: run every strategy on a synthetic random walk (no edge exists by construction) with zero
spread. A real engine/strategy bias would show up as a mean R clearly different from zero."""
import numpy as np, pandas as pd
import common as C, strategies as S

import sys
SUB = int(sys.argv[1]) if len(sys.argv) > 1 else 6
YEARS = int(sys.argv[2]) if len(sys.argv) > 2 else 6
SEEDS = [int(x) for x in sys.argv[3:]] or [11, 12, 13]
rows = []
for seed in SEEDS:
  rng = np.random.default_rng(seed)
  N = YEARS * 365 * 1440                # 24/7 1-minute bars
  sub = SUB                            # price steps per minute (tick granularity)
  lp = np.empty((N, sub)); last = 0.0
  for c0 in range(0, N, 200_000):
      c1 = min(N, c0 + 200_000)
      blk = np.cumsum(rng.standard_normal((c1 - c0) * sub) * (0.0004 / np.sqrt(sub))) + last
      lp[c0:c1] = blk.reshape(c1 - c0, sub); last = blk[-1]
  start = np.r_[0.0, lp[:-1, -1]]
  o = np.exp(start); c = np.exp(lp[:, -1]); h = np.exp(np.maximum(lp.max(1), start)); l = np.exp(np.minimum(lp.min(1), start))
  t0 = pd.Timestamp("2015-01-01").value // 10**9
  m1 = {"t": t0 + np.arange(N) * 60, "o": o * 100, "h": h * 100, "l": l * 100, "c": c * 100}
  sp = np.zeros(N)
  ctx = S.Ctx("BTCUSD", m1, sp)
  for name, (fn, _) in S.STRATEGIES.items():
      res = C.run_orders(m1, sp, C.make_orders(fn(ctx)), min_risk_sp=0)
      if len(res) < 3:
          print(name, "no trades"); continue
      se = res.R.std(ddof=1) / np.sqrt(len(res))
      rows.append(dict(sub=SUB, seed=seed, strategy=name, trades=len(res), avgR=res.R.mean(), z=res.R.mean() / se))
      print(f"{name:26s} trades={len(res):5d} avgR={res.R.mean():+.3f} z={res.R.mean()/se:+.2f}", flush=True)
f = "../results/traders/synthetic_null.csv"
import os
old = pd.read_csv(f) if os.path.exists(f) and "sub" in pd.read_csv(f).columns else None
new = pd.DataFrame(rows)
(pd.concat([old[old["sub"] != SUB], new]) if old is not None else new).to_csv(f, index=False)
