"""Revisione W26 dalla directory superiore a W26. Non importa i modelli in verifica."""
from pathlib import Path
import numpy as np,pandas as pd,os,multiprocessing as mp
import warnings
warnings.filterwarnings('ignore',category=RuntimeWarning)
P=Path('W26/privato'); repo=Path(__file__).parent
A=pd.read_csv(P/'settori_B.csv.gz')
base=pd.read_csv(P/'stime.csv.gz')
est=pd.read_csv(P/'stime_B.csv.gz')
keys=['area','g','t','settore']
feature=['m21','m63','m126','vol']
spec=['base','storico','breve','RETURN','HYBRID','FULL']
cols=[[],['H'],['m5','dd'],['RETURN'],['HYBRID'],['FULL']]
a=A.set_index(keys)
for work in [base,est]:
 chk=work.set_index(keys); ix=chk.index
 assert (a.loc[ix].y-chk.y).abs().max()<1.e-10
 assert chk.y.notna().all()
 assert (work.ultimo<=work.t-3).all() and (work.maturazione<=work.taglio).all()
 assert (work.apertura>work.ultima).all()
X=base.merge(est[keys+['p_'+u for u in spec[3:]]+['lambda_'+u for u in spec[3:]]],on=keys,validate='1:1')
G=A.groupby(['area','g']).groups
Z=X.groupby(['area','g']).groups
def review(key):
 t=A.loc[G[key]].sort_values(['t','settore'])
 ref=X.loc[Z[key]].sort_values(['t','settore'])
 ts=t.t.values
 ss=t.settore.values
 y=t.y.values
 dates=np.unique(ts)
 assert np.array_equal(dates,np.arange(58))
 good=np.isfinite(y)
 ext=ts>=24
 assert np.array_equal(ts[ext],ref.t) and np.array_equal(ss[ext],ref.settore)
 np.testing.assert_array_equal(np.isfinite(y[ext]),True)
 worst=0;tests=0;level_count=0;choices=0
 # SVD della matrice rettangolare, con date per frequenza mensile e non per confronto testuale.
 penalties=np.array([1.,.1,.01])
 fields=[t[feature+f].to_numpy() for f in cols]
 def run_svd(train,target,raw):
  xf=raw[train];y0=y[train];mid=y0.mean()
  mean=np.nanmean(xf,axis=0);std=np.nanstd(xf,axis=0)
  denom=np.where(std>1e-10,std,1.)
  left=np.nan_to_num((xf-mean)/denom)
  right=np.nan_to_num((raw[target]-mean)/denom)
  u,d,v=np.linalg.svd(left,full_matrices=False)
  z=(u.T@(y0-mid))*d
  q=z[:,None]/(d[:,None]**2+len(y0)*penalties)
  return mid+(right@v.T)@q
 predicted=np.empty((len(ref),len(spec)))
 picked=np.empty_like(predicted)
 flags=ref[['v'+str(i) for i in range(6)]].to_numpy()
 sizes=ref.n.values
 ixpred=np.cumsum(ext)-1
 for sector in np.unique(ss[ext]):
  own=(ss==sector)
  ok=(~own)&good
  valid_m=np.unique(ts[ok])
  forecasts={};scores={}
  for k in dates[16:]:
   at=ts==k
   tr=ok&(ts<=k-3)
   assert np.unique(ts[tr]).size>=8 and not (tr&own).any()
   val=ok[at]
   if not val.any() and k<24:continue
   p=np.array([run_svd(tr,at,x) for x in fields])
   level_count+=len(fields)
   if val.any():scores[k]=((p[:,val]-y[at][val][None,:,None])**2).mean(axis=1)
   if k<24 or not own[at].any():continue
   i=ixpred[own&at].item()
   folds=valid_m[valid_m<=k-3][-6:]
   assert np.array_equal(folds,flags[i]) and tr.sum()==sizes[i]
   L=np.array([scores[q] for q in folds]).mean(axis=0)
   j=L.argmin(axis=1)
   picked[i]=penalties[j]
   predicted[i]=p[:,own[at]].reshape(len(spec),3)[np.arange(len(spec)),j]
   tests+=1
 assert tests==len(ref)
 published=ref[['p_'+q for q in spec]].to_numpy()
 worst=np.abs(predicted-published).max()
 choices=int((picked!=ref[['lambda_'+q for q in spec]].to_numpy()).sum())
 assert worst<1.e-8 and choices==0,(key,worst,choices)
 return [*key,len(ref),level_count,tests*len(spec),worst,choices]
if __name__=='__main__':
 assert len(G)==93 and X.shape[0]==29168
 with mp.get_context('fork').Pool(int(os.getenv('NPROC','3'))) as pool:
  results=list(pool.imap(review,G))
 check=pd.DataFrame(results,columns='area g righe fit predizioni scarto_max penali_diverse'.split())
 out=check.groupby('area').agg(dict(righe='sum',fit='sum',predizioni='sum',scarto_max='max',penali_diverse='sum'))
 print(out)
 out.to_csv(repo/'verifica_SVD.csv')
