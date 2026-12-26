"""Ricostruzione delle chiusure di U76 fino alla fine di ottobre 2026, calendari di U87."""
from pathlib import Path
from zipfile import ZipFile
from io import BytesIO
import sys
import pandas as pd,numpy as np
P=Path('Perseo_F29/frozen/project')
sys.path.insert(0,str(P/'u76'))
from quotes import convert_bars,quote_frame
def src(name):
 return next(p for r in ['inputs','../inputs','../scores/inputs'] for p in Path(r).rglob(name))
def calendar(m):
 a=pd.read_csv('../workhist/GIORNI_STORIA.csv.gz').query('market==@m')
 b=pd.read_csv('../workhist/GIORNI_CODA_'+m+'.csv.gz')
 d=pd.DatetimeIndex(pd.concat([a,b]).date.unique()).sort_values()
 return d[d<'2026-11-02']
def generate(m):
 dates=calendar(m)
 if m!='TR':
  with ZipFile(src('PERSEO_U19_CODICE_RISULTATI.zip')) as z:
   def member(s):return next(p for p in z.namelist() if p.endswith('/'+s))
   a=np.load(BytesIO(z.read(member(('USA149' if m=='USA' else 'EU165')+'_ORIGINAL_STATE.npz'))))
   names=[t for t in a['tickers'] if '_CASH_' not in t]
   old=pd.DatetimeIndex(a['dates'])
   d=old[old<dates[0]].append(dates)
   p={}
   for k,label in [('O','OPEN'),('C','CLOSE')]:
    raw=pd.read_pickle(z.open(member(m+'_'+label+'.pkl'))).reindex(index=old,columns=names)
    p[k]=pd.DataFrame(a[k][:,:len(names)],index=old,columns=names).where(raw>0).reindex(d)
   print(m,'U19',p['O'].shape,old.min(),old.max(),flush=True)
  with ZipFile(src('OLC100_20261112_SOURCE_FINAL.zip')) as q, ZipFile(src('OLC100_CAPTURE_RECHECK_20261112.zip')) as anchors:
   for t in names:
    key=m+'_'+t+'.csv'
    a=quote_frame(anchors,'overlap/'+key).loc[:'2026-07-01']
    ratio=(p['C'][t].reindex(a.index)/a.adj_close).replace([np.inf,-np.inf],np.nan).dropna()
    if ratio.empty:continue
    first=(a.adj_close/a.Close).dropna().iloc[-1]
    f=quote_frame(q,'quotes/'+key)
    assert f.index.min()>pd.Timestamp('2026-07-01') or f.empty
    part=convert_bars(f,first)*ratio.iloc[-1];common=d.intersection(part.index)
    for k in p:p[k].loc[common,t]=part.loc[common,k]
 else:
  lookup=pd.read_csv('../scores/PERSEO_U40/inputs/TR1846_CLASSIFICATION.csv').set_index('isin')
  names=list(lookup.index)
  with ZipFile(src('PERSEO_U19_DATI_COMPLETI.zip')) as z:
   a=np.load(BytesIO(z.read(next(t for t in z.namelist() if t.endswith('TR1846_OHLCV.npz')))))
   old=pd.DatetimeIndex(a['dates']);d=old[old<dates[0]].append(dates)
  p={k:pd.DataFrame(index=d,columns=names,dtype=float) for k in 'OC'}
  with ZipFile(src('OLC108_ETF_EUR_UNIVERSO_AMPIO_20261115.zip')) as z:
   for j,t in enumerate(names):
    f=quote_frame(z,'OLC108/data/prices/'+lookup.at[t,'symbol']+'.csv.gz')
    panel=convert_bars(f,1.)
    panel['C']=panel.C.where(f.volume.gt(0)&f.observed)
    for k in p:p[k].iloc[:,j]=panel[k].reindex(d).values
    if j%300==0:print(m,j,flush=True)
 np.savez(m+'.npz',names=np.array(names,dtype=str),dates=d.to_numpy(),op=p['O'].to_numpy(),cl=p['C'].to_numpy())
 print(m,d.min(),d.max(),len(names),flush=True)
if __name__=='__main__':
 for m in sys.argv[1:]:generate(m)
