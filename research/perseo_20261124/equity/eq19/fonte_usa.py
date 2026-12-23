"""Diagnosi complementare sulla fonte prima della traduzione. Rendimento lordo da apertura ad apertura."""
import zipfile,pandas as pd,numpy as np
from pathlib import Path
z=zipfile.ZipFile(next(Path('archive').rglob('EU_Original39*.zip')))
z1=zipfile.ZipFile(next(Path('archive').rglob('OLC100_20261112_SOURCE_FINAL.zip')))
prefix='eu_original_retest_20261031/raw/_repeat1/'
f=pd.read_csv('tmp19/rank.csv',parse_dates=['date','known','score_date'])
names=np.load('tmp17/USA.npz')['names']
def load(t):
 a=pd.read_csv(z.open(prefix+t+'.csv'),parse_dates=['date'],index_col='date').sort_index().loc[:'2026-07-01']
 b=pd.read_csv(z1.open('quotes/USA_'+t+'.csv'),parse_dates=['date'],index_col='date').sort_index().loc['2026-07-02':]
 s=pd.concat([a.Open.where(a.Volume>0),(b.adj_open*b.bridge_scale_only).where(b.Volume>0)])
 assert s.index.is_unique
 return s
q=pd.DataFrame({t:load(t) for t in sorted(f.ticker.unique())})
p=pd.DatetimeIndex(sorted(f.date.unique())).append(pd.DatetimeIndex(['2026-11-02']))
o=q.loc[p]
r=(o.shift(-1)/o-1).iloc[:-1]
rows=[]
for k,v in [('R149',f),('R76',f[f.ticker.isin(names)])]:
 for d,g in v.groupby('date'):
  assert g.known.max()<d and g.score_date.max()<d
  a=r.loc[d];sel=g.sort_values('rank').ticker.iloc[:2]
  top=a.reindex(sel);assert top.notna().all()
  rows.append([k,d,top.mean(),a[g.ticker].mean(),a.rank(pct=True)[sel].mean(),(a.rank(pct=True)[sel]>.9).sum(),a.notna().sum(),len(g)])
x=pd.DataFrame(rows,columns='metodo data coppia universo rango_su149 top10 osservati ammessi'.split())
x.to_csv('eq19/fonte_usa.csv',index=False)
print(x.groupby('metodo').agg({'coppia':lambda a:np.expm1(np.log1p(a).mean()*12),'universo':'mean','rango_su149':'mean','top10':'sum','osservati':'min'}))
