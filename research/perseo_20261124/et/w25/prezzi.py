"""Confronto dei rendimenti usati nel punteggio con i prezzi nominali e le distribuzioni del conto TR."""
import pandas as pd,numpy as np
from pathlib import Path
p=Path('W25/privato');r=Path('W25/riepiloghi')
tr=pd.read_csv(p/'universo.csv',keep_default_na=False).query("market=='TR'").reset_index(drop=True)
with np.load('conto_TR/assi.npz') as z:d=pd.DatetimeIndex(z['dates']);assert np.array_equal(tr.ticker,z['names'])
with np.load('conto_TR/barre.npz') as a:op,lo,hi,cc,vol,dv,sp,obs=np.moveaxis(a['raw'],2,0)
with np.load('D2/inputs/Perseo_F29/frozen/corrette/TR.npz') as a:
 ix=pd.DatetimeIndex(a['dates']).get_indexer(d);assert ix.min()>=0
 adj=a['open'][ix]
 assert np.array_equal(a['names'],tr.ticker.values)
dv=np.nan_to_num(dv)
valid=(obs==1)&(op>0)&(vol>0)&(lo<=op+1e-6)&(hi>=op-1e-6)&(adj>0)
ids=tr.symbol.isin(pd.read_csv(p/'aperture.csv').symbol).values
with np.errstate(all='ignore'):
 diff=((op[1:]+dv[1:])/op[:-1]-adj[1:]/adj[:-1])*1.e4
ii,jj=np.nonzero((abs(diff)>10)&valid[1:]&valid[:-1]&ids[None,:]&(d[1:]>='2024-01-03')[:,None])
ix=ii+1
b=pd.DataFrame(dict(symbol=tr.symbol.values[jj],data=d[ix],scarto_pb=diff[ii,jj],precedente=dv[ii,jj],corrente=dv[ix,jj],seguente=dv[np.minimum(ix+1,len(d)-1),jj]))
print(b.to_string(index=False))
b.to_csv(p/'scarti.csv',index=False)
s=pd.read_csv(p/'scelte.csv.gz').query("area=='TR' and g!='FULL' and k in ('D','R') and valutabile>0").copy()
s['anno']=s.mese.str[:4]
i=d.get_indexer(s.inizio);h=d.get_indexer(s.fine);j=pd.Index(tr.ticker).get_indexer(s.ticker)
assert min(i.min(),h.min(),j.min())>=0
div=dv.cumsum(0);s['nominale']=np.where(valid[i,j]&valid[h,j],100*((op[h,j]+div[h,j]-div[i,j])/op[i,j]-1),np.nan)
a=s.groupby(['lag','anno','g','mese','k'])[['rendimento','nominale']].agg(['count','mean']).unstack().dropna()
t=a[(a['nominale']['count']==2).all(axis=1)]
u=pd.DataFrame({k:t[k]['mean'].D-t[k]['mean'].R for k in ['rendimento','nominale']})
u['scarto']=u.nominale-u.rendimento;u['n']=1
v=u.groupby(['lag','anno']).agg(dict(rendimento='mean',nominale='mean',scarto='mean',n='sum'))
print(v);v.to_csv(r/'alternative_prezzi.csv',float_format='%.10g')
