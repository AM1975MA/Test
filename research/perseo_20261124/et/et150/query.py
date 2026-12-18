import sys,numpy as np
from pathlib import Path
m,date,n=sys.argv[1:]
assert m in ('USA','EU','TR')
base=Path(__file__).resolve().parent
d=np.load(base.parent/'et148'/(m+'_daily.npz'))
a=np.load(base/(m+'_alerts.npz'))
t=list(d['day']).index(date);col=list(a['names']).index(n)
ix=a['a']==t
tags='R1 R2 R3 R4 R5 S1 S2 S3 D1 D2 D3 D4 D5'.split()
print('date,market,ticker,policy,tags')
for j,v in zip(a['b'][ix],a['alerts'][ix,col]):
    print(date,m,d['tick'][j],n,' '.join(tag for k,tag in enumerate(tags) if v&(1<<k)),sep=',')
