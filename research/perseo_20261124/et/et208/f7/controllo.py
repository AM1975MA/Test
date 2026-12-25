"""Verifica M6 con soluzioni ricalcolate direttamente sulle sole etichette scadute."""
from pathlib import Path
import pandas as pd,numpy as np
W=Path('workf7/tmp12');D=Path('et208/f7');F=Path('inputs/Perseo_F29/frozen')
feat={'y':('list ridge top mom alpha risk ridgegap pastret corr'.split(),'pr'),'dd':('paststd pastdd corr risk'.split(),'pd')}
res=[]
for tag in 'AC':
 s=pd.read_pickle(W/tag/'fit')
 assert (s.known<s.date).all() and (s.date<s.end).all()
 s['m']=s.date.dt.to_period('M')
 for mon,g in s[s.market=='TR'].groupby('m'):
  h=s[(s.end<mon.start_time)&s.y.notna()&s.dd.notna()].copy()
  if h.m.nunique()<12:
   assert g.pr.isna().all() and g.pd.isna().all()
   continue
  weight=1/(h.groupby(['market','date']).a.transform('size')*h.groupby(['m','market']).date.transform('nunique')*h.groupby('m').market.transform('nunique')*h.m.nunique())
  assert abs(weight.sum()-1)<1e-10
  err=[]
  for key,(cols,pred) in feat.items():
   X=h[cols].values;V=X.T*weight.values
   beta=np.linalg.solve(V@X+np.eye(len(cols))/12,V@h[key].values)
   error=abs(g[cols].values@beta-g[pred].values).max()
   assert error<1e-10
   err.append(error)
  res.append([tag,mon,h.end.max(),len(h),len(g),*err])
pd.DataFrame(res,columns='ramo mese scadenza_max righe_fit previsioni_TR errore_rendimento errore_calo'.split()).to_csv(D/'controllo.csv',index=False)
f=pd.concat([pd.read_csv(x) for x in sorted((F/'project/u76/results/TR').glob('CANDIDATI*.gz'))])
f=f[f.eligible&f['rank'].notna()]
assert f[['date','score_date','known']].notna().all().all()
f=f[f.date<'2026-11-02']
x=f.groupby(f.date.str[:7])[['date','score_date','known']].max()
ref=pd.read_csv('esecuzione/C/date_TR.csv').iloc[1:]
x['plan']=ref.date.groupby(ref.date.str[:7]).min()
assert len(x)==82 and (x[['date','score_date','known']].max(axis=1)<x.plan).all()
x.to_csv(D/'date_u76.csv',index=False)
