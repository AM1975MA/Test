from pathlib import Path
import numpy as np,pandas as pd
D=Path(__file__).resolve().parent
R=D.parent;T=R/'tmp194';O=D/'out'
O.mkdir(exist_ok=True);T.mkdir(exist_ok=True)
areas=['TR','USA','EU'];names=['UNICA','UO','X','E0013'];scs=['base','cost','lag','joint']
pairs=[(1,0),(2,0),(3,0),(2,1),(3,1),(2,3)];eps=1e-12
gr={'catalogo':slice(90,91),'panieri':slice(90)}
med=lambda x:np.median(x,axis=0)
def save(file,cols,rows,folder=O):
 x=pd.DataFrame(rows,columns=cols.split())
 assert not x.isna().any().any()
 x.to_csv(folder/(file+'.csv'),index=False,float_format='%.12g')
def load(m):
 z=np.load(T/(m+'.npz'));v=z['nav'];ix=z['mesi'];d=z['giorni']
 assert np.all(v>0) and v.shape==(91,4,4,len(d)) and len(ix)==59 and ix[-1]==len(d)-1
 assert list(d[ix[[0,24,-1]]])==['2022-01-03','2024-01-02','2026-11-02']
 return z,v,ix,d
def dd(w):return 1-(w/np.maximum.accumulate(w,axis=-1)).min(-1)
def sums(a,k):
 x=np.cumsum(a,axis=-1);return x[...,k-1:]-np.concatenate([x[...,:1]*0,x[...,:-k]],axis=-1)
