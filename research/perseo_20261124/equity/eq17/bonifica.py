from inventario import *
import warnings
warnings.filterwarnings("ignore",category=RuntimeWarning)
G=['open','high','low','close','volume']
dates=['2023-12-04','2023-12-05','2023-12-06','2025-10-24','2026-03-06']
dt=pd.DatetimeIndex(np.load('inputs/Perseo_F29/frozen/corrette/TR.npz')['dates'])
nom=np.load(T/'olc.npy',mmap_mode='r')
un=pd.read_csv('inputs/Perseo_F29/frozen/project/u91/risultati/panieri_attivi.csv.gz')
cat=cat.loc[np.load('inputs/Perseo_F29/frozen/corrette/TR.npz')['names']]
ct=cat.reset_index().set_index('symbol')
ut=pd.read_csv(T/'universo.csv')
patch=[];todo=[];quality=[];counts=[];odd=[];extr=[];errors=[]
def geo(x):
 o,h,l,c,v=x.T
 return (v>0)&(l>0)&(h>=np.maximum(o,c)-1e-6)&(l<=np.minimum(o,c)+1e-6)
def fields(t):return t[['o','h','l','c','v']].values
for m in ['EU','TR','USA']:
 a=carica(m);d=pd.DatetimeIndex(a['dates']);names=a['names'];syms=ut[ut.area==m].symbol.values
 assert (ut[ut.area==m].codice.values==names).all()
 tags=un[un.market==m].set_index('ticker')
 prices=np.stack([a[k] for k in G],axis=2);p=prices[:,:,3]>0
 gap=~p&np.maximum.accumulate(p,0)&np.maximum.accumulate(p[::-1],0)&(d<='2026-11-02')[:,None]
 use=d.get_indexer(dates)
 print(m,use,flush=True);use=use[use>=0]
 flags=np.zeros_like(gap);qidx=dt.get_indexer(d)
 for j,s in enumerate(syms):
  t=names[j];isin=t if m=='TR' else tags.loc[t,'isin']
  de=s.endswith('.DE');z=s[:-3] if de else s
  ft=T/'ft'/(z+'_full.csv.gz');yf=T/'yahoo'/(s+'.csv.gz');source='FT' if de else 'Yahoo'
  q=prices[:,j];need=gap[:,j]
  if not (ft if de else yf).is_file():
   todo.append([m,t,s,'fonte assente',need.sum()]);continue
  if de:
   ff=pd.read_csv(ft,index_col=0,parse_dates=True)
   if not ff.index.is_unique:todo.append([m,t,s,'date duplicate',need.sum()]);continue
   f=fields(ff.reindex(d))
   if z in ('OD7F','OD7L'):
    if m=='TR':
     ext=ff.loc[(ff.index>=cat.loc[t,'listing_first_date'])&geo(fields(ff))].copy()
     ext['isin']=t;ext['symbol']=s;extr.append(ext)
    todo.append([m,t,s,'ETC separato',len(ff)]);continue
   if s not in ct.index and yf.exists():
    r=pd.read_csv(yf,index_col=0,parse_dates=True).reindex(d)[G].values;start=d[0];k=None
   elif s not in ct.index or not (ct.loc[s,'isin']==isin):
    todo.append([m,t,s,'ISIN senza riscontro OLC',need.sum()]);continue
   else:
    k=cat.index.get_loc(isin)
    r=nom[qidx.clip(min=0),k,:5].copy();r[qidx<0]=np.nan
    start=cat.loc[isin,'listing_first_date']
  else:
   ff=pd.read_csv(yf,index_col=0,parse_dates=True)
   if not ff.index.is_unique:todo.append([m,t,s,'date duplicate',need.sum()]);continue
   f=r=ff.reindex(d)[G].values;start=d[0]
  valid=geo(f);ok=geo(r)&(q[:,3]>0)&(q[:,4]>0)&valid
  same=(abs(f[:,3]-r[:,3])<=.0052)&(abs(f[:,0]-r[:,0])<=.0052)
  match=ok&same
  # Due riscontri sul prezzo della stessa linea e sul coefficiente che riconduce alle rettifiche del pannello.
  scale=q[:,3]/r[:,3]
  idx=np.arange(len(d))
  left=np.maximum.accumulate(np.where(match,idx,-1))
  right=np.minimum.accumulate(np.where(match,idx,len(d))[::-1])[::-1]
  L=left.clip(min=0);U=right.clip(max=len(d)-1)
  between=(left>=0)&(right<len(d))&((idx-left)<=10)&((right-idx)<=10)&(abs(scale[L]/scale[U]-1)<=1e-6)
  # Riscontri indipendenti in caso di divergenza sui prezzi. I volumi discordanti non sono aggiornati.
  volok=(f[:,4]==r[:,4])
  known=ok&(d<='2026-11-02')
  suspect=known&~same
  if de:
   for i in np.flatnonzero(suspect):errors.append([m,t,s,d[i],*f[i],*r[i]])
  candidate=valid&need
  sel=candidate&between&(d>=start)&((r[:,4]<=0)|np.isnan(r[:,4])|(same&volok))&(match.sum()>=10)
  # Non aprire periodi discontinui o con operazioni sul capitale note nella finestra.
  if de and k is not None:
   events=np.nan_to_num(nom[qidx.clip(min=0),k,5])!=0
   events|=np.nan_to_num(nom[qidx.clip(min=0),k,6],nan=1)!=1
   ev=events.cumsum();sel&=(ev[U]==ev[L])
  # Integrità della serie fra i riscontri.
  sel&=(f[:,3]>.65*r[L,3])&(f[:,3]<1.5*r[L,3])&(f[:,3]>.65*r[U,3])&(f[:,3]<1.5*r[U,3])
  if not de:sel[:]=False
  stale=np.zeros_like(sel)
  if z in ('V50A','UET0','ETLS'):
   period=(d>='2021-01-04')&(d<='2022-07-11')
   li=np.flatnonzero(match&(d<'2021-01-04'))[-1]
   ri=np.flatnonzero(match&(d>'2022-07-11'))[0]
   flat=(r[:,1]==r[:,2])&(abs(r[:,3]-r[li,3])<.0001)
   print('stale',m,s,li,ri,flat[period].sum(),(volok&period&valid).sum(),scale[li],scale[ri],flush=True)
   if abs(scale[li]/scale[ri]-1)<1e-6 and flat[period].sum()>=380 and (volok&period&valid).sum()>=200:
    stale=period&valid&flat&(q[:,3]>0)&(abs(q[:,3]/r[:,3]/scale[li]-1)<1e-6)
    L[stale]=li;U[stale]=ri;sel|=stale
  flags[:,j]=sel
  quality.append([m,t,s,source,need.sum(),candidate.sum(),(sel&need).sum(),known.sum(),(known&same).sum(),(known&~volok).sum(),(need&(f[:,4]==0)).sum()])
  for i in np.flatnonzero(sel):
   vals=f[i].copy()
   if geo(r[i:i+1])[0] and same[i] and volok[i]:vals=r[i].copy()
   if stale[i]:vals[4]=q[i,4]
   factor=scale[L[i]]
   adj=vals.copy();adj[:4]*=factor
   patch.append([m,t,isin,s,d[i],'riporto' if stale[i] else 'vuoto',source,d[L[i]],d[U[i]],factor,scale[U[i]],*vals,*adj,q[i,0]])
   for col,x in zip(G,adj):a[col][i,j]=x
  for i in use:
   if not need[i]:continue
   reason='integrata' if sel[i] else 'senza volume positivo' if f[i,4]==0 else 'barra assente' if np.isnan(f[i,4]) else 'vincoli di verifica'
   odd.append([m,t,s,d[i],reason,*f[i]])
 for i in use:
  counts.append([m,d[i],p[i].sum(),gap[i].sum(),flags[i].sum(),gap[i].sum()-flags[i].sum(),(a['close'][i]>0).sum()])
 print(m,flags.sum(),flush=True)
 np.savez(T/(m+'.npz'),**a)
def put(x,c,n,root=T):
 b=pd.DataFrame(x,columns=c.split());b.to_csv(root/(n+'.csv'),index=False);return b
pa=put(patch,'area codice isin symbol data tipo fonte prima dopo scala scala_dopo o h l c v open high low close volume apertura_precedente','rettifiche')
assert not pa.duplicated(['area','codice','data']).any() and geo(pa[G].values).all()
print(pa.groupby(['area','fonte']).symbol.agg(['size','nunique']))
put(todo,'area codice symbol motivo n','da_verificare')
put(quality,'area codice symbol fonte vuoti candidate aggiunte confronti coerenti volumi_diversi senza_volume','riscontri')
print(put(counts,'area data presenti vuoti aggiunte residui finali','sedute',R))
put(odd,'area codice symbol data esito o h l c v','cinque_date')
put(errors,'area codice symbol data oFT hFT lFT cFT vFT oOLC hOLC lOLC cOLC vOLC','disaccordi')
pd.concat(extr).to_csv(T/'ETC_separati.csv')
