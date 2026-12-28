"""Regressioni W26. Un mercato e un paniere per volta. Nessuna osservazione del settore testato nel fit."""
from settori import *
import multiprocessing as mp,sys
lams=np.array([1.,.1,.01])
core=['m21','m63','m126','vol']
spec={'base':core,'storico':core+['H'],'breve':core+['m5','dd']}
extra={k:core+[k] for k in ['RETURN','HYBRID','FULL']}
def fit(x,y):
 assert len(x)==len(y) and np.isfinite(y).all()
 mu=np.nan_to_num(np.nanmean(x,axis=0));sd=np.nanstd(x,axis=0)
 sd=np.where(sd>1.e-10,sd,1.)
 u=np.nan_to_num((x-mu)/sd)
 b=np.linalg.solve((u.T@u)[None]+(lams*len(y))[:,None,None]*np.eye(x.shape[1]),(u.T@(y-y.mean()))[:,None])[:,:,0]
 return mu,sd,y.mean(),b
def predict(spec,x):
 mu,sd,ym,b=spec
 return ym+np.nan_to_num((x-mu)/sd)@b.T
def compute(a,limit=57,subset=None):
 # La variabile fine identifica la data di chiusura dell'etichetta. Viene confrontata col taglio in ogni fit.
 t=a.t.values;sec=a.settore.values;y=a.y.values
 end=a.fine.values;cut=a.taglio.values;entry=a.apertura.values
 assert (a.ultima<a.apertura).all() and (a.taglio<a.ultima).all()
 res=[];log=[]
 idx=np.arange(len(t));allfeatures=list(dict.fromkeys(sum(specs.values(),[])))
 mat=a[allfeatures].to_numpy(float)
 slices=[np.array([allfeatures.index(u) for u in cols]) for cols in specs.values()]
 for s in np.unique(sec):
  other=sec!=s
  train=other & np.isfinite(y)
  cache={}
  def calibrate(j):
   if j in cache:return cache[j]
   ref=cut[t==j][0];tr=train & (end<=ref)
   assert np.unique(t[tr]).size>=8 and (t[tr]<j).all() and (sec[tr]!=s).all()
   x0=mat[tr];y0=y[tr]
   z=[fit(x0[:,sl],y0) for sl in slices]
   cache[j]=(z,tr.sum(),end[tr].max(),t[tr].max())
   return cache[j]
  def score(j):
   pre=calibrate(j)[0]
   test=train & (t==j)
   x0=mat[test];y0=y[test]
   assert x0.shape[0]>0
   return np.array([np.mean((predict(mod,x0[:,sl])-y0[:,None])**2,axis=0) for mod,sl in zip(pre,slices)])
  val={}
  for i in idx[(~other)&(t>=24)&(t<=limit)]:
   j=t[i]
   if subset is not None and j not in subset:continue
   eligible=train & (end<=cut[i])
   dates=np.unique(t[eligible])[-6:]
   assert len(dates)==6
   for v in dates:
    assert (end[train & (t==v)]<=cut[i]).all() and (cut[t==v]<entry[t==v]).all()
    if v not in val:val[v]=score(v)
   loss=np.mean([val[v] for v in dates],axis=0);best=np.argmin(loss,axis=1)
   models,n,mature,latest=calibrate(j)
   yh=[predict(mod,mat[i:i+1,sl])[0,k] for mod,sl,k in zip(models,slices,best)]
   res.append([a.index[i],*yh,*lams[best]])
   log.append([a.index[i],n,mature,latest,*dates,*[calibrate(v)[2] for v in dates],*loss.ravel()])
 return res,log
def one(key):
 a=panel.loc[loc[key]].sort_values(['t','settore'])
 results,logs=compute(a)
 # Prefisso fisico a tre tagli per ognuno dei 93 universi. Né righe future né etichette immature.
 for k in [24,41,48]:
  part=a.loc[a.t<=k].copy()
  part.loc[part.fine>part.taglio.max(),'y']=np.nan
  new,proof=compute(part,k,{k})
  chosen=set(a.index[a.t==k])
  expect=[r for r in results if r[0] in chosen]
  np.testing.assert_array_equal(new,expect)
  assert proof==[r for r in logs if r[0] in chosen]
 return results,logs
if __name__=='__main__':
 suffix='_B' if 'B' in sys.argv else '_alt' if 'alt' in sys.argv else ''
 specs=extra if suffix=='_B' else spec
 panel=pd.read_csv(P/f'settori{suffix}.csv.gz')
 loc=panel.groupby(['area','g']).groups
 assert len(loc)==93
 with mp.get_context('fork').Pool(5) as pool:
  result=list(pool.imap(one,loc,chunksize=1))
 rows=sum([r for r,l in result],[]);logs=sum([l for r,l in result],[])
 f=pd.DataFrame(rows,columns=['id']+['p_'+k for k in specs]+['lambda_'+k for k in specs]).set_index('id')
 l=pd.DataFrame(logs,columns=['id','n','maturazione','ultimo']+['v'+str(i) for i in range(6)]+['fine_fit'+str(i) for i in range(6)]+[f'mse_{k}_{v}' for k in specs for v in lams]).set_index('id')
 u=panel[panel.t>=24].join(f,validate='1:1').join(l,validate='1:1')
 assert u.n.notna().all() and (u.maturazione<=u.taglio).all() and (u.ultimo<=u.t-3).all()
 assert u.groupby(['area','g','mese']).ngroups==3162
 for k in specs:u['err_'+k]=(u['p_'+k]-u.y)**2
 u.to_csv(P/f'stime{suffix}.csv.gz',index=False,compression={'method':'gzip','mtime':0})
 print(u.groupby('area').agg({'n':['size','min','max'],'y':'count',**{'err_'+k:'mean' for k in specs}}),flush=True)
