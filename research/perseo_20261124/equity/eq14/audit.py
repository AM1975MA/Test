from pathlib import Path
import numpy as np,pandas as pd
T=Path('tmp12');R=Path('eq14');F=Path('inputs/Perseo_F29/frozen')
records=[];duplicates=[];hold=[];trace=[]
for m in ['TR','EU','USA']:
 a=dict(np.load(F/'corrette'/f'{m}.npz'));names=pd.Index(a['names']);h=pd.DatetimeIndex(a['dates'])
 days=pd.DatetimeIndex(np.load(T/f'prices_{m}.npz')['dates'])
 x=dict(np.load(T/f'{m}_CM.npz'));ix=x['ix']
 u=pd.read_csv(T/f'{m}_109.csv',parse_dates=['date','known']).query("date<'2026-11-02'")
 mask=~u.date.dt.to_period('M').duplicated()
 assert (u.known<u.date).all() and mask.sum()==82
 tr=pd.read_csv(T/f'{m}_tr.csv',parse_dates=['date','trade']).query("trade<'2026-11-02'")
 ref=pd.read_csv(F/'m5'/f'plan_{m}.csv',parse_dates=['date','known']).dropna(subset=['a']).query("date<'2026-11-02'")
 pd.testing.assert_frame_equal(u.reset_index(drop=True),ref[u.columns].reset_index(drop=True))
 v=dict(np.load(T/f'storico{m}.npz'));v.update(dict(np.load(T/f'auto{m}.npz')))
 v['F7']=x['pairs'];v['AF']=np.load(T/f'{m}_AM.npz')['pairs']
 base=v['U109']
 def origin(tag):
  source=np.load((T/'rep14' if tag=='C' else Path('esecuzione/A'))/f'plans_{m}_NO_CLUSTER.npz')
  positions=source['ix'];t=source['plan'][0]
  keep=t[:,0]<len(names)
  pos=positions[keep];main=~days[pos].to_period('M').duplicated()
  return t[keep][main]
 for tag,lab,pre in [('C','F7','U109'),('A','AF','AP')]:
  data=origin(tag);pair=data[:,:2].astype(int)
  assert (np.sort(pair)==np.sort(v[lab])).all()
  assert ((pair!=v[pre]).any(1)==data[:,6].astype(bool)).all()
  v[lab]=pair
 np.testing.assert_array_equal(np.sort(v['F7']),np.sort(x['ids'][1,ix]))
 for k,b in v.items():
  assert (b>=0).all()
  same=(b==base).all(1);cnt=(b[:,:,None]==base[:,None,:]).any(2).sum(1)
  duplicates.append([m,k,len(b),same.sum(),sum(cnt==2),sum(cnt==1),sum(cnt==0),sum((b!=v['F7']).any(1))])
  for d,t in zip(days[ix],b):trace.append([m,d,k,*[names[j] if j<len(names) else 'CASH' for j in t]])
 hold.append([m,len(u),int(mask.sum()),int((u.date[mask].values==days[ix]).sum()),len(tr),sum(tr.source_count==0),sum(tr.exact==2),sum(tr.exact==1),sum(tr.exact==0),sum((v['U108']!=base).any(1)),sum((base!=v['F7']).any(1)),sum((v['AP']!=v['AF']).any(1))])
 for phase,t,dt in [('U109',base,days[ix]),('F7',v['F7'],days[ix]),('X',np.load(T/f'{m}_C.npz')['pairs'],days[np.load(T/f'{m}_C.npz')['ix']])]:
  j=t.ravel();d=dt.repeat(2);i=h.get_indexer(d);assert (i>=127).all()
  before=np.isfinite(a['close'][i-1,j])
  full=(np.isfinite(np.diff(np.log(a['close'][i[:,None]+np.arange(-127,0),j[:,None]]),axis=1)).sum(1)>=100)
  op=a['open'][i,j]>0;vol=a['volume'][i,j]>0
  z=pd.DataFrame(dict(area=m,fase=phase,data=d,ticker=names[j],precedente=before,storia=full,apertura=op,volume=vol))
  if m=='TR':
   cat=pd.read_csv(F/'project/u64/results/CATALOGO_TR.csv',index_col='isin').loc[names[j]]
   for col in ['inception_date','listing_first_date','first_price']:
    dates=pd.to_datetime(cat[col],errors='coerce').values
    z[col]=np.where(pd.isna(dates),'ignota',np.where(dates<=d,'ok','successiva'))
  records.append(z)
z=pd.concat(records);z.to_csv(T/'disponibilita.csv',index=False)
pd.DataFrame(trace,columns='area data fase a b'.split()).to_csv(T/'piani14.csv',index=False)
pd.DataFrame(duplicates,columns='area fase mesi ordine_uguale stessa_coppia uno nessuno diversi_F7'.split()).to_csv(R/'concordanza.csv',index=False)
pd.DataFrame(hold,columns='area piani mensili stessa_data tracce fonte_vuota due_diretti uno_diretto zero_diretti modifiche_U109 modifiche_F7 modifiche_F7_A'.split()).to_csv(R/'replica.csv',index=False)
rows=[]
for (m,phase),g in z.groupby(['area','fase']):
 for k in ['precedente','storia','apertura','volume','inception_date','listing_first_date','first_price']:
  s=g[k].dropna()
  if len(s):rows.append([m,phase,k,len(s),s.isin([True,'ok']).sum(),sum(s=='ignota'),s.isin([False,'successiva']).sum(),g.ticker.nunique()])
pd.DataFrame(rows,columns='area fase controllo n conferme ignoti negativi codici'.split()).to_csv(R/'copertura.csv',index=False)
