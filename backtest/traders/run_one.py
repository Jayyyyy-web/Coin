import sys, time
import numpy as np, pandas as pd
import common as C, strategies as S
sym=sys.argv[1]; names=sys.argv[2:]
m1=C.load_m1(sym); sp=C.spread_arr(sym,m1['c'])
t0=time.time(); ctx=S.Ctx(sym,m1,sp); print('ctx',round(time.time()-t0,1))
for nm in names:
    f,_=S.STRATEGIES[nm]; t0=time.time(); rows=f(ctx); od=C.make_orders(rows); res=C.run_orders(m1,sp,od)
    st=C.stats(res.R.values) if len(res) else {}
    print(nm, len(rows), {k:round(v,3) for k,v in st.items()}, round(time.time()-t0,1),'s')
    if len(res): print(res.status.value_counts().to_dict())
