"""Lettura e controlli dei singoli conti ET184."""
from pathlib import Path
import numpy as np,pandas as pd,os,json,hashlib,itertools,sys
D=Path(__file__).resolve().parent;root=D.parent;O=D/'out';W=root/'tmp184';W.mkdir(exist_ok=True)
s=json.loads((O/'schema.json').read_text());M=s['markets'];SC=s['scenarios'];K=list(s['models']);P=s['main']
idc=K.index;N=len(K);C=len(s['metrics'])
assert C==9 and len(P)==24 and P==K[:24] and len(set(K))==N and len(set(s['years'].values()))==1
Y=next(iter(s['years'].values()))
train=np.array([i for i in range(1,301) if (i-1)%100<70]);valid=np.setdiff1d(np.arange(1,301),train)
def save(d,f):
 d.to_csv(O/f,index=False,float_format='%.13g',compression={'method':'gzip','mtime':0} if str(f).endswith('.gz') else None)
def load(stage):
 z=np.load(W/(stage+'.npy'),mmap_mode='r')
 rs=train if stage=='train' else np.r_[valid,0]
 assert z.shape==(len(rs),3,N,4,C+58)
 if stage=='valid':rs=rs[:-1];z=z[:-1]
 data=z.reshape(-1,N,4,C+58).transpose(1,0,2,3)
 return data,np.repeat(rs,3),np.tile(M,len(rs))
def openall():
 assert seal()
 a,r,m=load('train');b,v,n=load('valid')
 z=np.load(W/'valid.npy',mmap_mode='r')[-1].transpose(1,0,2,3)
 return np.concatenate([a,b,z],axis=1),np.r_[r,v,0,0,0],np.concatenate([m,n,M])
def seal():
 return hashlib.sha256((O/'scelte.json').read_bytes()).hexdigest()==(O/'sigillo.txt').read_text().strip()
def universe(a,label):
 return np.isin(a,{'TUTTI':M,'ESTERI':M[:2]}.get(label,[label]))
def rolling(log,w):
 t=np.cumsum(log,axis=-1);return np.expm1((t[...,w-1:]-np.concatenate([np.zeros_like(t[...,:1]),t[...,:-w]],axis=-1))*(12/w))
def years(m,start,stop):
 y=np.array([(pd.Timestamp(s['dates'][k][stop])-pd.Timestamp(s['dates'][k][start])).days/365.2425 for k in M])
 return np.select([m==k for k in M],y,default=np.nan)
def rank(log,m,stop,dd=None):
 z=log[:,:,:stop];x=np.expm1(z.sum(-1)/years(m,0,stop))
 q=rolling(z,12);w=np.median(q,axis=1)
 d=pd.DataFrame(dict(modello=K,stabile=np.median(w,axis=1),p10fin=np.quantile(w,.1,axis=1),med=np.median(x,axis=1),p10=np.quantile(x,.10,axis=1)))
 if dd is not None:d['perdita90']=np.quantile(dd,.9,axis=1)
 return d
def champion(d,criterion='stabile'):
 keys=['stabile','p10fin','med'] if criterion=='stabile' else ['med','p10']
 return d.sort_values(keys+['modello'],ascending=[False]*len(keys)+[True]).iloc[0].modello
def code(k):
 v=s['models'][k]
 return ', '.join(str(v[c]) for c in ('rule','typ','pol','cap','shock'))
