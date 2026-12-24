import os
for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'): os.environ[k]='1'
import pandas as pd,numpy as np,zipfile
from pathlib import Path
from itertools import combinations
w=Path('p17b')
def read(p):return pd.read_csv(p,float_precision='round_trip')
def write(df,name):df.to_csv(w/(name+'.csv.gz'),float_format='%.17g',index=False,compression={'method':'gzip','mtime':0})
areas=['TR','USA','EU']
pen=np.array([.01,.1,1,10])
blocks={'R':['shock','dd'],'E':['fade','fewer'],'D':['disp','gap']}
core='m1 m5 m10 m20 mvol'.split()
base=core+['mb5','mb20']
mods={'noB':core,'no5':core+['mb20'],'noVol':[k for k in base if k!='mvol']}
for n in range(4):
 for c in combinations('RED',n):mods['W'+''.join(c)]=base+['L'+f for b in c for f in blocks[b]]
def build(a):
 dat=read('p17/'+a+'_data.csv.gz')
 d=dat[dat.weekly==1].reset_index(drop=True).copy()
 z=np.load('pannelli/'+a+'.npz');c=z['close'];v=z['volume'];dates=pd.DatetimeIndex(z['dates'])
 sym='XLK XLF XLE XLV XLI XLY XLP XLU XLB'.split() if a=='USA' else [n+'.DE' for n in 'EXV3 EXV1 EXH1 EXV4 EXH4 EXV5 EXH3 EXH9 EXV6'.split()]
 with zipfile.ZipFile('input/ETF/Perseo_EQ17_dati.zip') as f:univ=read(f.open('controlli/universo.csv'))
 names=univ[univ.area==a].set_index('symbol').loc[sym].codice
 sec=pd.Index(z['names']).get_indexer(names);assert len(set(sec))==9 and min(sec)>=0
 with np.errstate(divide='ignore',invalid='ignore'):
  r=np.diff(np.log(np.where((c>0)&(v>0),c,np.nan)),axis=0,prepend=np.nan)
 r[abs(r)>.35]=np.nan
 rows=[]
 for q in d.itertuples():
  t=q.t; assert str(dates[t].date())==q.date and q.fit_end<t
  ids=np.fromstring(q.members,dtype=int,sep=';'); fam=np.fromstring(q.fam,dtype=int,sep=';')
  _,ii,n=np.unique(fam,return_inverse=True,return_counts=True)
  wt=1/n[ii]/len(n);x=r[t-19:t+1,ids];m=x@wt
  assert np.allclose([m[-5:].sum(),m.std(),(x[-5:].sum(0)>0)@wt],[q.m5,q.mvol,q.mb5],atol=1.e-11,rtol=0)
  neg=np.maximum(-x[-5:],0)@wt;fall=(x[-5:]<0)@wt
  delta=lambda arr:arr[:3].mean()-arr[3:].mean()
  s=r[t-4:t+1,sec].sum(0);j=np.isfinite(s);s=s[j]
  assert len(s)>=2 or (a=="EU" and q.date=="2020-06-05")
  rows.append([max(0,-q.m5)/(q.mvol*np.sqrt(5)),max(0,-np.cumsum(m[::-1]).min()),delta(neg),delta(fall),s.std() if len(s)>=2 else 0,(s>0).mean()-q.mb5 if len(s)>=2 else 0,len(s),(s>0).sum(),*np.where(j, r[t-4:t+1,sec].sum(0),np.nan)])
 extra=sum(blocks.values(),[]);d[extra+['nsec','possec']+['sec'+str(i) for i in range(9)]]=rows
 d['weak']=(d.mb5.round(12)<=.5).astype(int)
 for f in extra:d['L'+f]=d.weak*d[f]
 d['cut']=dat.groupby(dat.date.str[:7]).t.min().reindex(d.date.str[:7]).values
 print(a,d.nsec.value_counts().to_dict(),flush=True)
 return d
def run(d,a,ix,ref):
 d=d[d['index']==ix].reset_index(drop=True).copy()
 t=d.t.values;y=d.M2.values;month=d.date.str[:7].values;ok=np.isfinite(y)&(y!=0)
 low=d.weak.to_numpy()==1
 assert (np.diff(t)>0).all()
 d['highdisp']=(d.disp>d.disp.expanding().median().shift()).astype(int)
 predictions={};audit=[]
 for model,features in mods.items():
  X=d[features].values;assert np.isfinite(X).all()
  F=np.full((len(d),4),np.nan);P=np.full(len(d),np.nan)
  for m in np.unique(month[month>='2022']):
   now=month==m;cut=d.cut.values[now][0];tr=(t+2<cut)&ok;nv=tr&(month>='2022');n=tr.sum()
   assert n>30 and (t[tr]+2).max()<cut<=t[now].min()
   mu=y[tr].mean();a0=X[tr].mean(0);sd=X[tr].std(0).clip(1e-8);z=(X[tr]-a0)/sd
   cov=z.T@z/n;b=z.T@(y[tr]-mu)/n
   coef=np.stack([np.linalg.solve(cov+p*np.eye(len(b)),b) for p in pen],1)
   F[now]=mu+((X[now]-a0)/sd)@coef
   j=None
   if m>='2024':
    loss=((F[nv]-y[nv,None])**2).mean(0)
    assert np.isfinite(loss).all() and nv.sum()>30 and (t[nv]+2).max()<cut
    j=loss.argmin();res=y[nv]-F[nv,j];P[now]=(res[:,None]+F[now,j]>0).mean(0)
    if model=='W':
     d.loc[now,'freq']=(y[tr]>0).mean()
     for flag in [False,True]:d.loc[now&(low==flag),'cond']=(y[tr&(low==flag)]>0).mean()
   audit.append([a,ix,model,m,n,cut,max(t[tr])+2,nv.sum(),max(t[nv])+2 if nv.any() else None,pen[j] if j!=None else None])
  predictions[model]=P
 out=pd.concat([d,pd.DataFrame(predictions)],axis=1).loc[month>='2024'].copy()
 s=ref[(ref.area==a)&(ref['index']==ix)&(ref.weekly==1)]
 assert np.array_equal(s.date.values,out.date.values) and np.allclose(s.W,out.W,rtol=0,atol=1e-14)
 out['OLD']=s.OLD.values;out['daily']=s.D.values
 assert out[list(mods)+['cond','freq','OLD','daily']].notna().all().all()
 print('P17 verified',a,ix,len(out),flush=True)
 return out.drop(columns=['members','fam','M2','mass2']),audit
if __name__=='__main__':
 ref=read('p17/pred.csv.gz');rows=[];audit=[]
 for a in areas:
  d=build(a)
  for ix in ['all','ex']:
   df,au=run(d,a,ix,ref);rows.append(df);audit+=au
 write(pd.concat(rows),'locked')
 write(pd.DataFrame(audit,columns='area ix model month n cut last nv lastval penalty'.split()),'audit')
