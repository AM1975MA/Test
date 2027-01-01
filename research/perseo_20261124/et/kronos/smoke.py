import evaluate as e
import pandas as pd,numpy as np
rng=np.random.default_rng(42)
rows=[]
for m in e.areas:
 for h in e.hs:
  for t in range(24):
   n=17
   a=pd.DataFrame(rng.normal(size=(n,4)),columns=['y','continuita','anno','vol21'])
   for model in e.models:
    for suffix in ['','_risk','_a','_b','_a_risk','_b_risk','_sd']:a[model+suffix]=rng.normal(size=n)
   rows.append(dict(area=m,H=h,data=pd.Timestamp('2025-11-07')+pd.Timedelta(days=t*7),**e.stats_one(a)))
f=pd.DataFrame(rows);s=e.summarize(f);e.bounds(f,s)
print(s.shape,'OK')
