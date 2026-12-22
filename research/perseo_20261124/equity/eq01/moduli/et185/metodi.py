"""Definizioni numeriche ET185. Esecuzione dalla radice con et185/sottofile."""
import os,sys,hashlib,json
for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):os.environ[k]='1'
from pathlib import Path
import numpy as np,pandas as pd
BASE185=Path(__file__).resolve().parents[1]
OUT5=BASE185/'et185/out';TMP=BASE185/'tmp185'
OUT5.mkdir(exist_ok=True);TMP.mkdir(exist_ok=True)
STOR=['R3','R2','S11','E14','E0414','E0414+C','UNICA']
DINAM=['P','V','C0','CH','CK','G0','G1','DIN','FAV','DIRETTO']
NOMI=STOR+['R2dal24']+DINAM
AREE=['USA','EU','TR']
FO=['origine','meta','B','T','H','K']
START=pd.Period('2024-01','M').ordinal
def save(df,name):
 df.to_csv(OUT5/name,index=False,float_format='%.12g',compression={'method':'gzip','mtime':0} if str(name).endswith('.gz') else None)
def dump(o,name):
 (OUT5/name).write_text(json.dumps(o,indent=2,ensure_ascii=False)+'\n')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def pesi(d):
 # Un peso per mese in ogni area. Fattore 1/n_aree dopo l'eventuale esclusione di un trimestre.
 f=pd.DataFrame(d[:,[11,9,16,14,15]].astype(int),columns=list('amdij'))
 n=f.groupby(list('amdij'),sort=False).i.transform('size')
 b=1/n
 c=b/f.assign(b=b).groupby(list('amd'),sort=False).b.transform('sum')
 return (c/f.assign(c=c).groupby(list('am'),sort=False).c.transform('sum')).to_numpy()
def fit(train,te,w):
 x=train[:,:6];y=train[:,[6,7,20,21,22,23]]
 w=w/w.sum();mu=w@x;s=np.sqrt(w@((x-mu)**2));s[s<1e-10]=1
 h=np.clip((x-mu)/s,-3,3);xx=np.clip((te[:,:6]-mu)/s,-3,3)
 av=w@h;prior=w@y;u=h-av
 beta=np.linalg.solve((u.T*w)@u+np.eye(6),(u.T*w)@(y-prior))
 out=prior-av@beta+xx@beta;out[:,0]=np.clip(out[:,0],0,1)
 return out
def estim(t,te,wt):
 w=wt.copy();T=np.empty((len(te),6))
 for a in range(3):
  b=t[:,11]==a;c=te[:,11]==a;w[b]/=w[b].sum()
  T[c]=fit(t[b],te[c],w[b])
 return fit(t,te,w),T
def cal(a,b,w,n):
 if n<6:return 0.,.5
 w=w/w.sum();s=np.sqrt(w@(a*a))
 if s<1.e-13:return 0.,.5
 xx=np.c_[np.ones(len(a)),a/s];lam=12/n
 d,v=np.linalg.solve((xx.T*w)@xx+lam*np.eye(2),(xx.T*w)@b+lam*np.array([0,.5*s]))
 return d,float(np.clip(v/s,0,1))
def forecast(x,nfit):
 d=x.reshape(-1,24);g=np.full((len(d),20),np.nan)
 main=np.arange(len(d))<nfit*x.shape[1];month=d[:,9];area=d[:,11]
 valid=np.isfinite(d[:,:6]).all(1)
 elig=valid&main&np.isfinite(d[:,[6,7,20,21,22,23]]).all(1)
 g[:,0:2]=d[:,12:14];g[:,2:4]=.5*(g[:,:2]+[.5,0])
 audit=[]
 for q in range(START-12,START+34,3):
  plan=(month>=q)&(month<q+3);cut=d[plan&main,17].min()
  assert d[plan,17].min()==cut and (d[plan,16]>cut).all()
  tr=elig&(d[:,10]<q)&(d[:,18]<=cut)
  te=plan&valid;ix=np.flatnonzero(te);t=d[tr];e=d[te]
  if min(len(np.unique(t[t[:,11]==a,9])) for a in range(3))<9:continue
  wt=pesi(t);B,T=estim(t,e,wt);H=.5*(B+T)
  g[te,4:10]=np.c_[B[:,:2],T[:,:2],H[:,:2]]
  g[te,12:16]=H[:,2:]
  if q>=START:
   qq=t[:,9].astype(int)//3;leave=[]
   for f in np.unique(qq):
    mask=qq!=f
    b,l=estim(t[mask],e,wt[mask])
    leave.append((b[:,2:]+l[:,2:])*.5)
   k=len(leave);g[te,16:20]=np.std(leave,axis=0)*np.sqrt(k-1)
  for a in range(3):
   good=tr&(area==a)&np.isfinite(g[:,8]);n=len(np.unique(month[good]))
   w=pesi(d[good]) if n else np.array([]);active=ix[e[:,11]==a]
   row=[str(pd.Period(ordinal=q,freq='M')),AREE[a],int(cut),int(d[tr,18].max()),np.sum(tr&(area==a)),len(np.unique(month[tr&(area==a)])),n]
   for j,anchor in enumerate([.5,0.]):
    la,lb=cal(g[good,8+j]-anchor,d[good,6+j]-anchor,w,n)
    g[active,10+j]=anchor+la+lb*(g[active,8+j]-anchor);row.extend([la,lb])
   audit.append(row)
  g[te,10]=np.clip(g[te,10],0,1)
 g[month<START]=np.nan
 assert np.isfinite(g[(month>=START)&valid]).all()
 logs=pd.DataFrame(audit,columns='trimestre area cutoff ultimoEsito n mesi mesiCal ibP slopeP ibV slopeV'.split())
 for label in ['cutoff','ultimoEsito']:logs[label]=logs[label].map(lambda v:pd.Timestamp.fromordinal(v).strftime('%Y-%m-%d'))
 return g.reshape(*x.shape[:2],-1),logs
def policies(x,p):
 # Segno positivo favorisce il primo fondo. Valori assenti o esatta parità lasciano R3.
 def concord(k):
  a,b=p[:,:,k],p[:,:,k+1]
  return np.where((a>.5)&(b>0),-1,np.where((a<.5)&(b<0),1,0))
 c=concord(10);s=np.sign(.5-p[:,:,10]);v=np.sign(-p[:,:,11])
 u,h,j,l=[np.where(c>0,p[:,:,i],p[:,:,i+1]) for i in [12,16,14,18]]
 g0=c*(u>0);g1=c*(u>h)
 din=np.where((j>2*l)&(j>u),g1*1.5,g1)
 a,b=p[:,:,12],p[:,:,13]
 direct=np.where((a>b)&(a>p[:,:,16]),1,np.where((b>a)&(b>p[:,:,17]),-1,0))
 A=np.stack([s,v,concord(0),concord(8),c,g0,g1,din,np.maximum(din,0),direct],axis=1)
 A=np.nan_to_num(A,nan=0.)
 w=np.where(A==1,2/3,np.where(A==-1,1/3,.5+A/6))
 assert np.all((w==.5)|np.isfinite(p[:,None,:,0]))
 return w
