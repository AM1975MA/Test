"""Settori e segnali ricavati dalle sole chiusure disponibili alla data."""
from pathlib import Path
import numpy as np,pandas as pd,warnings
P=Path('W27/privato');R=Path('W27/riepiloghi')
A=['TR','USA','EU'];G=['FULL']+[f'{i:02}{j}' for i in range(1,16) for j in 'AB']
K=['area','g','t','settore']
def savepriv(df,name):
 df.to_csv(P/(name+'.csv.gz'),index=False,compression={'method':'gzip','mtime':0})
def save(df,name):
 df.to_csv(R/(name+'.csv'),index=False,float_format='%.12g')
def feature(L):
 assert len(L)==127
 with warnings.catch_warnings():
  warnings.simplefilter('ignore',RuntimeWarning)
  r=np.diff(L,axis=0)
  good=np.isfinite(L[-1])&(np.isfinite(r).sum(0)>=100)
  def mom(h,j=0):return np.expm1(L[-1-j]-L[-1-j-h])*100.
  data=np.stack([mom(21),np.nanstd(r[-21:],axis=0,ddof=1)*100,mom(63),mom(5),mom(5)-mom(5,5),mom(10)-mom(10,10)],axis=1)
 return good,data
def from_market(m,c):
 with np.load(f'D2/inputs/Perseo_F29/frozen/corrette/{m}.npz') as u:
  assert (u['names']==c.ticker).all()
  d=pd.DatetimeIndex(u['dates']);op=u['open'];L=np.log(u['close'])
 assert d.is_monotonic_increasing and d.is_unique
 months=pd.period_range('2021-10','2026-10',freq='M')
 mask=~c.settore.isin(['','metalli_preziosi']) & ~c.indice.str.contains('^(?:msci|ftse) korea |gold miners|commodity producers gold')
 assert all(((c[f'{i:02}A'].astype(int)+c[f'{i:02}B'].astype(int))==1).all() for i in range(1,16))
 assert c[mask].groupby('family').settore.nunique().max()==1
 chunks=[];dates=[]
 for t,p in enumerate(months,-3):
  b=d.searchsorted(p.start_time)+1;u=b-2
  cut=d.searchsorted((p-1).start_time)
  e=d.searchsorted((p+1).start_time)+int(t!=57)
  assert d[cut]<d[u]<d[b]<d[b+5]<d[e]
  good,z=feature(L[:u+1][-127:])
  # Verifica sulle origini di gennaio e su tagli intermedi e finale.
  if t in (0,12,24,29,36,42,48,57):
   spoiled=L.copy(order='K');spoiled[u+1:]=1.e3
   g2,z2=feature(spoiled[u-126:u+1]);np.testing.assert_equal(good,g2);np.testing.assert_allclose(z,z2,atol=1.e-12,rtol=0,equal_nan=True)
  def target(i):
   return np.where((op[b]>0)&(op[i]>0),100*(op[i]/op[b]-1),np.nan)
  lines=np.flatnonzero(good&mask.to_numpy())
  q=pd.DataFrame(z[lines],columns='m21 vol m63 m5 a5 a10'.split(),index=lines)
  q['t']=t;q['y']=target(e)[lines];q['y5']=target(b+5)[lines]
  chunks.append(q)
  dates.append([t,str(p),*(str(d[i].date()) for i in (cut,u,b,b+5,e))])
 dates=pd.DataFrame(dates,columns='t mese taglio ultima apertura fine5 fine'.split())
 q=pd.concat(chunks).join(c[['settore','family']+G[1:]],how='left')
 out=[]
 for g in G:
  r=q if g=='FULL' else q[q[g]]
  k=['t','settore']
  f=r.groupby(k+['family'],sort=True)['m21 vol m63 m5 a5 a10 y y5'.split()].mean()
  for v in ['m5','a5']:
   f['up'+v]=(f[v]>0).astype(float).where(f[v].notna())
  j=f.groupby(level=k,sort=True)
  a=j.mean().drop(columns=['upm5','upa5'])
  a['c5']=j.upm5.mean().where(j.upm5.count()>=2)
  a['ca']=j.upa5.mean().where(j.upa5.count()>=2)
  a['cs']=j.m21.std(ddof=1)
  a['nf']=j.size();a['n21']=j.m21.count();a['ny']=j.y.count();a['ny5']=j.y5.count()
  a['nc']=a[['c5','ca','cs']].notna().sum(axis=1)
  # Ritardi su calendario, anche se manca un settore.
  seq=a.m21.unstack().reindex(range(-3,58))
  lag=pd.concat([seq.shift(i).stack(future_stack=True) for i in [1,2,3]],axis=1,keys=[1,2,3]).reindex(a.index)
  a['mem']=lag.mean(axis=1,skipna=False)
  a['pos']=lag.gt(0).mean(axis=1).where(a.mem.notna())
  a=a.reset_index().merge(dates,on='t',validate='m:1')
  out.append(a[a.t>=0].assign(area=m,g=g))
 return pd.concat(out,ignore_index=True)
def main():
 c=pd.read_csv('W25/privato/universo.csv',keep_default_na=False).merge(pd.read_csv('W19/privato/settori.csv',keep_default_na=False),on=['market','ticker','indice','gruppo17'],validate='1:1',how='left')
 assert c.settore.notna().all()
 a=pd.concat([from_market(m,c[c.market==m].reset_index(drop=True)) for m in A],ignore_index=True).sort_values(K).reset_index(drop=True)
 old=pd.read_csv('W26/privato/settori.csv.gz',float_precision='round_trip').sort_values(K).reset_index(drop=True)
 for k in K+['mese','taglio','ultima','apertura','fine']:np.testing.assert_equal(a[k].values,old[k].values)
 for k in ['m21','m63','vol','m5','y']:np.testing.assert_allclose(a[k],old[k],atol=1.e-10,rtol=0,equal_nan=True)
 np.testing.assert_equal(a.m21.values<0,old.m21.values<0)
 assert a.groupby(K[:3]).ngroups==93*58
 savepriv(a,'pannello')
 # H rimane fuori dal fit. Solo per la lettura separata di W26C.
 savepriv(old[K+['H']],'storico')
 a['calo']=a.m21.lt(0);a['completo']=a.calo & a.nc.eq(3);a['senza_mem']=a.calo&a.mem.isna()
 a['base']=a.m21.notna();a['insieme']=np.where(a.g.eq('FULL'),'intero','panieri')
 a['esterno']=a.t.ge(24)
 for y in ['y','y5']:
  a['val_'+y]=a.calo&a[y].notna();a['pari_'+y]=a.calo&a[y].eq(0)
 h=a.groupby(['area','insieme','esterno','mese']).agg(righe=('t','size'),**{v:(v,'sum') for v in 'base calo completo senza_mem val_y pari_y val_y5 pari_y5'.split()}).reset_index()
 save(h,'copertura')
 print(h.groupby(['area','insieme','esterno']).sum(numeric_only=True).to_string())
 print('casi',a[a.calo&a.esterno].groupby('area').size(),'mesi con un calo',a[a.calo&a.esterno].groupby(K[:3]).ngroups)
if __name__=='__main__':main()
