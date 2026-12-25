from pathlib import Path
import pandas as pd,numpy as np
W=Path('W03');rows=[]
for f in sorted((W/'lean/out').glob('*.csv')):
 key=f.stem.split('_')[-1];folder=Path('feed03')/key/'et206'
 h=pd.read_csv(f);p=pd.read_csv(folder/'python.csv')
 assert (h.date==p.date).all()
 a=pd.read_csv(f.with_suffix('.fills'));b=pd.read_csv(folder/'python.fills')
 assert len(a)==len(b)
 delta=max(abs(p.nav-h.nav))
 diff=[max(abs(a[k]-b[k])) for k in ['day','id','stop','price','quantity','fee']]
 assert max(diff[:3])==0 and max([delta,*diff])<1e-6,(key,delta,diff)
 rows.append([key,len(h),len(a),delta,*diff])
assert len(rows)==6
t=pd.DataFrame(rows,columns='caso giorni ordini delta_nav giorno id stop prezzo quote costo'.split())
t.to_csv(W/'lean.csv',index=False)
print(t.to_string(index=False),t.ordini.sum())
