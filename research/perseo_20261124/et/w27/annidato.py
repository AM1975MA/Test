"""Walk-forward per area, gruppo, orizzonte e settore. Ogni cache appartiene a un solo taglio dati e a un solo settore escluso."""
from pannello import *
import multiprocessing as mp,os,itertools
LAM=np.array([1.,.1,.01])
COL='m21 vol mem pos f21 f63 a5 a10 c5 ca cs'.split()
USE=np.array([[1,1]+[int(bool(s&b)) for b in (1,1,2,2,4,4,8,8,8)] for s in range(16)],float)
BMODE=os.environ.get('W27B')=='1'
if BMODE:
 COL='m21 vol f21 f63 m63 peer21 peer63 rank21 rank63'.split()
 USE=np.array([[1,1,0,0,0,0,0,0,0],[1,1,1,1,0,0,0,0,0],
 [1,1,0,0,1,0,0,0,0],[1,1,1,1,1,0,0,0,0],
 [1,1,0,0,1,1,1,0,0],[1,1,0,0,1,0,0,1,1]],float)
NS=len(USE)
def models(X,Y,B):
 # Le soluzioni per i 16 sottoinsiemi sono riunite in un sistema a blocchi indipendenti.
 # Azzerare colonne assenti con penalità positiva equivale a ometterle.
 assert len(Y)==len(X) and 0<Y.sum()<len(Y)
 with warnings.catch_warnings():
  warnings.simplefilter('ignore',RuntimeWarning)
  mu=np.nanmean(X,0);sd=np.nanstd(X,0)
 sd=np.where(sd<1.e-10,1.,sd)
 tr=np.nan_to_num((X-mu)/sd);te=np.nan_to_num((B-mu)/sd)
 freq=Y.mean()
 cov=(tr.T@tr)/len(Y)
 cross=tr.T@(Y-freq)/len(Y)
 lhs=USE[:,:,None]*cov*USE[:,None,:]
 sol=np.linalg.solve(lhs[:,None,:,:]+LAM[None,:,None,None]*np.eye(X.shape[1]),(USE*cross)[:,None,:,None])[...,0]
 return freq,np.clip(freq+te@sol.transpose(0,2,1),.01,.99)
def make(a,hr,subset=None):
 endcol,ycol=('fine','y') if hr=='mese' else ('fine5','y5')
 t=a.t.to_numpy();sec=a.settore.to_numpy()
 calo=a.m21.to_numpy()<0
 y=a[ycol].to_numpy();target=(y>0).astype(float)
 end=a[endcol].values;cut=a.taglio.values
 assert (a.taglio<a.ultima).all() and (a.ultima<a.apertura).all() and (a.apertura<a[endcol]).all()
 rc=a[['m21','m63']].values
 X=a.reindex(columns=COL).to_numpy(float)
 res=[];log=[];miss=[]
 n=t.max()+1
 cutby=a.groupby('t').taglio.first().to_numpy()
 endby=a.groupby('t')[endcol].first().to_numpy()
 assert np.array_equal(np.unique(t),np.arange(n))
 if BMODE:
  same=(t[:,None]==t[None,:]) & (sec[:,None]!=sec[None,:])
  ratios=[(v[:,None]>v[None,:]).astype(float)+.5*(v[:,None]==v[None,:]) for v in rc.T]
 for s in np.unique(sec):
  other=sec!=s
  tests=np.flatnonzero(calo&(~other)&(t>=24))
  if subset is not None:tests=tests[t[tests]==subset]
  if not len(tests):continue
  # Ogni confronto di addestramento e validazione esclude anche il settore esterno.
  for k in range(2):
   good=other&np.isfinite(rc[:,k])
   total=np.bincount(t[good],weights=rc[good,k],minlength=n)
   qty=np.bincount(t[good],minlength=n)
   denom=qty[t]-good
   peers=np.divide(total[t]-np.where(good,rc[:,k],0),denom,out=np.full(len(t),np.nan),where=denom>0)
   X[:,(2 if BMODE else 4)+k]=rc[:,k]-peers
   if BMODE:
    X[:,5+k]=peers
    mask=same&good[None,:]
    assert np.array_equal(mask.sum(1),denom)
    X[:,7+k]=np.divide((ratios[k]*mask).sum(1),denom,out=np.full(len(t),np.nan),where=(denom>0)&np.isfinite(rc[:,k]))
  lab=other&calo&np.isfinite(y)
  vmonths=np.unique(t[lab]);cache={};trains={}
  def training(j):
   if j not in trains:
    tr=np.flatnonzero(lab & (end<=cutby[j]))
    assert (t[tr]<j).all() and (sec[tr]!=s).all()
    trains[j]=tr if len(np.unique(t[tr]))>=8 and 0<target[tr].sum()<len(tr) else None
   return trains[j]
  def val(j):
   if j not in cache:
    tr=training(j);va=np.flatnonzero(lab & (t==j))
    assert len(va) and np.all(end[tr]<=cutby[j]) and np.all(sec[va]!=s)
    f,p=models(X[tr],target[tr],X[va])
    cache[j]=((p-target[va,None])**2).mean(axis=1),end[tr].max(),len(tr)
   return cache[j]
  for i in tests:
   j=t[i];tr=training(j)
   v=[k for k in vmonths if endby[k]<=cut[i] and training(k) is not None][-6:]
   if len(v)<6 or tr is None:
    miss.append([a.index[i],hr,len(v)]);continue
   assert max(endby[v])<=cut[i] and max(end[tr])<=cut[i]
   loss=np.stack([val(k)[0] for k in v]).mean(0);which=loss.argmin(1)
   freq,p=models(X[tr],target[tr],X[i:i+1]);pred=p[np.arange(NS),0,which]
   res.append([a.index[i],hr,len(tr),len(np.unique(t[tr])),end[tr].max(),freq,*pred,*LAM[which],*(X[i,2:4] if BMODE else X[i,4:6])])
   log.append([a.index[i],hr,*v,*endby[v],*[val(k)[1] for k in v],*[val(k)[2] for k in v],*loss.ravel()])
 return res,log,miss
def worker(key):
 a=panel.loc[loc[key]].sort_values(['t','settore'])
 results=[];logs=[];miss=[];proof=[]
 for hr in ('mese','5s'):
  r,l,m=make(a,hr)
  for yearlo,yearhi in [(24,35),(36,47),(48,57)]:
   # Prima origine con un calo per ogni anno e gruppo, futuro fisicamente assente.
   j=int(a.loc[(a.m21<0)&a.t.between(yearlo,yearhi),'t'].min())
   b=a[a.t<=j].copy()
   for c,d in [('y','fine'),('y5','fine5')]:b.loc[b[d]>b.taglio.max(),c]=np.nan
   rr,ll,mm=make(b,hr,j)
   ids=set(a.index[a.t==j])
   for x,xp in [(r,rr),(l,ll),(m,mm)]:
    expect=[v for v in x if v[0] in ids]
    assert len(expect)==len(xp)
    for row,other in zip(expect,xp):
     assert len(row)==len(other)
     for v,w in zip(row,other):
      if isinstance(v,str):assert v==w
      else:assert v==w or (np.isnan(v) and np.isnan(w))
   proof.append([*key,hr,j,len(rr),len(mm)])
  results+=r;logs+=l;miss+=m
 return results,logs,miss,proof
if __name__=='__main__':
 panel=pd.read_csv(P/'pannello.csv.gz',float_precision='round_trip')
 loc=panel.groupby(['area','g']).groups
 assert len(loc)==93
 with mp.get_context('fork').Pool(int(os.environ.get('JOBS',5))) as pool:
  result=list(pool.imap(worker,loc,chunksize=1))
 r,l,m,f=([row for a in result for row in a[i]] for i in range(4))
 def labels(k,n=6):return [k+str(j) for j in range(n)]
 pred=pd.DataFrame(r,columns=['id','orizzonte','n','n_mesi','maturazione','freq']+labels('p',NS)+labels('l',NS)+['f21','f63'])
 log=pd.DataFrame(l,columns=['id','orizzonte']+labels('v')+labels('fine_v')+labels('fine_fit')+labels('n_fit')+[f'brier_{k}_{v}' for k in range(NS) for v in LAM])
 miss=pd.DataFrame(m,columns=['id','orizzonte','origini'])
 assert len(pred)+len(miss)==2*((panel.t>=24)&(panel.m21<0)).sum()
 pred=pred.join(panel,on='id',validate='m:1')
 assert (pred.maturazione<=pred.taglio).all() and not pred.duplicated(['id','orizzonte']).any()
 log=log.join(panel[K+['mese','taglio']],on='id',validate='m:1')
 suf='_B' if BMODE else ''
 savepriv(pred,'stime'+suf);savepriv(log,'tarature'+suf);savepriv(miss.join(panel[K],on='id'),'omessi'+suf)
 savepriv(pd.DataFrame(f,columns='area g orizzonte t casi omessi'.split()),'prefissi'+suf)
 print('omessi',len(m),'verifiche prefisso',len(f),'casi controllati',sum(x[-2] for x in f))
 print(pred.groupby(['area','orizzonte']).agg({'p0':'count','n':['min','max'],'n_mesi':'min','g':'nunique'}).to_string())
