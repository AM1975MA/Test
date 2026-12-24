import os
for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'): os.environ[k]='1'
import numpy as np,pandas as pd
from itertools import product
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
areas=['TR','USA','EU']
pen=np.array([.01,.1,1.,10.])
def read(f):return pd.read_csv(f,float_precision='round_trip')
def write(df,f):df.to_csv(f+'.csv.gz',index=False,compression={'method':'gzip','mtime':0},float_format='%.17g')
def run(ar,ix):
 data=read(ar+'_data.csv.gz')
 d=data[data['index']==ix].reset_index(drop=True)
 x=d['m1 m5 m10 m20 mvol mb5 mb20'.split()].values
 t=d.t.values;w=d.weekly.values==1;mo=d.date.str[:7].values;y=d.M2.values
 ok=np.isfinite(y)&(y!=0);u=np.arange(len(t))
 assert np.all(np.diff(t)==1) and np.isfinite(x).all() and (d.fit_end<t).all()
 assert np.diff(t[w]).min()>=2
 masks={'D':u>=0,'W':w,'OLD':w,'N':~w}
 for name,k in [('A',4),('B',2),('F',5)]:
  for j in range(k):masks[name+str(j)]=(u-j)%k < (2 if name=='A' else 1)
 for j in range(1,5):masks['H'+str(j)]=np.r_[w[j:],np.zeros(j,bool)]
 # Matched fit sizes: complete consecutive quartets of mature observations.
 for j in range(4):masks['Q'+str(j)]=masks['A'+str(j)]
 for j in range(2):masks['T'+str(j)]=masks['B'+str(j)]
 S={k:np.full((len(t),4),np.nan) for k in masks}; audit=[];outs=[];raw=[]
 for m in np.unique(mo[mo>='2022']):
  now=mo==m;cut=t[now].min();v=(mo>='2022')&(t+2<cut)&ok
  chosen={}; forecasts={}
  for k,mask in masks.items():
   old=k=='OLD';start=t[now&w].min() if old else cut
   tr=(t+2<start)&ok&mask; test=(now&w) if old else now
   if k[0] in 'QT':
    q=((t+2<cut)&ok)[:len(t)//4*4].reshape(-1,4).all(1)
    tr &= np.r_[np.repeat(q,4),np.zeros(len(t)%4,bool)]
   n=tr.sum();assert n>30 and (t[tr]+2).max()<start
   mu=y[tr].mean();a=x[tr].mean(0);sd=x[tr].std(0).clip(1e-8);z=(x[tr]-a)/sd
   cov=z.T@z/n;b=z.T@(y[tr]-mu)/n
   coef=np.stack([np.linalg.solve(cov+p*np.eye(len(b)),b) for p in pen],1)
   S[k][test]=mu+((x[test]-a)/sd)@coef
   valid=(mo>='2022')&(t+2<start)&ok&mask
   if k in ['D','W','OLD']:forecasts[k]=((y[tr]>0).mean(),valid)
   for sel,vl in [('self',valid)]+([('cross',v&(w if k=='D' else True))] if k in ['D','W'] else []):
    loss=((S[k][vl]-y[vl,None])**2).mean(0) if vl.any() else np.full(4,np.nan)
    key=k if sel=='self' else k+'x'
    j=loss.argmin() if m>='2024' else None
    if j!=None:
     assert vl.sum()>30 and (t[vl]+2).max()<start and np.isfinite(loss).all()
     chosen[key]=j
    audit.append([ar,ix,m,key,start,n,(t[tr]+2).max(),(np.diff(t[tr])==1).sum(),vl.sum(),(t[vl]+2).max() if vl.any() else None,pen[j] if j!=None else None,*loss])
   if m>='2024' and k in ('D','W'):
    for j in range(4):raw.append([ar,ix,m,k,pen[j],mu,*coef[:,j]])
  if m<'2024':continue
  out=d.loc[now,'area index date t weekly day mb5'.split()].copy()
  P={}
  def calibrate(k,j,vl,test=now):
   res=y[vl]-S[k][vl,j]; assert np.isfinite(res).all() and len(res)>30
   return (res[:,None]+S[k][test,j]>0).mean(0)
  for k in ('D','W','OLD'):P['Freq'+k]=np.full(now.sum(),forecasts[k][0])
  P['OLD']=np.full(now.sum(),np.nan);P['OLD'][w[now]]=calibrate('OLD',chosen['OLD'],forecasts['OLD'][1],now&w)
  for k in masks:
   if k=='OLD':continue
   P[k]=calibrate(k,chosen[k],v&masks[k])
   P[k+'_D']=calibrate(k,chosen['D'],v)
   for j in range(4):P[k+'_p'+str(j)]=calibrate(k,j,v)
   if k in ('D','W'):
    P[k+'x']=calibrate(k,chosen[k+'x'],v&(w if k=='D' else True))
    P[k+'xSelfCal']=calibrate(k,chosen[k+'x'],v&masks[k])
    P[k+'pred']=S[k][now,chosen[k]]
    for j in range(4):P[k+'_own'+str(j)]=calibrate(k,j,v&masks[k])
  for f,r,c in product('DW',repeat=3):
   P[f+r+c]=calibrate(f,chosen[r],v&masks[c])
  for k in 'DW':assert np.array_equal(P[k],P[k*3])
  outs.append(pd.concat([out,pd.DataFrame(P,index=out.index)],axis=1))
 df=pd.concat(outs);ref=read(ar+'_locked.csv.gz')
 for mode,k in [('daily','D'),('weekly','OLD')]:
  s=ref[(ref['index']==ix)&(ref['mode']==mode)]
  a=df[df.weekly==1] if k=='OLD' else df
  assert np.array_equal(a.date.values,s.date.values) and np.allclose(a[k],s.RVP,rtol=0,atol=1e-14)
  assert np.array_equal(a[k]>=.5,s.RVP>=.5)
 assert df.drop(columns='OLD').notna().all().all()
 print(ar,ix,'replicated',len(df),df.weekly.sum(),flush=True)
 return df,audit,raw
if __name__=='__main__':
 out=[];audit=[];raw=[]
 for ar,ix in product(areas,['all','ex']):
  z,a,b=run(ar,ix);out.append(z);audit+=a;raw+=b
 write(pd.concat(out),'pred')
 write(pd.DataFrame(audit,columns='area ix month fit cut n end adjacent nv endv lambda mse0 mse1 mse2 mse3'.split()),'audit')
 write(pd.DataFrame(raw,columns='area ix month fit penalty mu m1 m5 m10 m20 mvol mb5 mb20'.split()),'coef')
