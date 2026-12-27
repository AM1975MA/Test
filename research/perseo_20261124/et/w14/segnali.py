from pathlib import Path
import numpy as np,pandas as pd,sys,ctypes as ct
from itertools import product
sys.path.insert(0,'W13')
import conto13 as c
B=Path('W14')
scen={'base':(0,15,10,.10,False),'stress1':(1,30,50,.05,False),'stress2':(2,30,50,.05,False),'estremo':(1,30,50,.01,False),'consuntivo':(2,30,50,.05,True)}
# A soglia originale, L soglia alta, D dimensionamento, S sostituzione
codes=[''.join(p) for p in product('ALDS','RM','01','01','01')]
base=codes[0]
def init(m):
 global q,d,mo,op,lo,pc,obs,conf,med,div,vol,tk,n,N,orig,a,b,ok,lr,mask,ix,first
 q=c.carica(m);d=pd.DatetimeIndex(q['dates']);mo=np.flatnonzero(~d.to_period('M').duplicated())
 op,lo,pc,obs,conf,med,div=c.griglia(m,m=='TR')
 tk=pd.Index(q['tickers']);N=len(tk)-2;n=len(d);a,b=mo[48],mo[82]
 with np.load(f'D2/inputs/Perseo_F29/frozen/corrette/{m}.npz') as raw:
  offset=pd.DatetimeIndex(raw['dates']).get_loc(d[0])
  vol=raw['volume'][offset:offset+n]
  lr=np.diff(np.log(raw['close'][offset-1:offset+n]),axis=0)
 if m=='TR':vol=np.load('conto_TR/barre.npz')['raw'][:,:,4]
 ok=pd.DataFrame(vol>0).rolling(20).sum().shift().to_numpy()>=18
 mask=np.load(f'W10/maschere_{m}.npz')['robust'][:,:N]
 orig=dict(np.load(f'W10/{m}_obiettivi.npz'))
 z=np.load(f'D2/et182/disegno/plans_{m}_D.npz')
 ix=z['ix'];first=ix[~d[ix].to_period('M').duplicated()]
 assert np.array_equal(d[first[-34:]].to_period('M'),d[mo[48:82]].to_period('M'))
 p=pd.read_csv('D2/et12/dati/piani.csv',parse_dates=['date','known','prior'])
 p=p[(p.market==m)&(p.date<d[-1])]
 assert (p.known<p.date).all() and (p.prior.isna()|(p.prior<p.date)).all() and d[ix].equals(pd.DatetimeIndex(p.date))
 return z['plan'][0]
def control(m):
 for tag,key in [('OHE','H_E0013'),('ORU','R10_UNICA')]:
  s,w,mode,br,cap,shock=[orig[key+'_'+k] for k in 'ids weights mode brake cap shock'.split()]
  for sc,params in [('base',{}),('ritardo2',dict(lag=2)),('combinato',dict(lag=1,bp=30,volume=.01,slip=50))]:
   v,f,*_=c.simula(m,s,w,mode,q['dist'] if br.all() else .055,cap,a,b,vols=vol,shock=shock,**dict(dict(intere=1,liquid=True,slip=10),**params))
   for name,x in [('nav',v),('ordini',f)]:
    z=np.load(f'W13/supp/{m}_{name}.npz');np.testing.assert_array_equal(x,z[tag+'_'+sc])
 print(m,'W13 OK',flush=True)
def trail(raw,monthly=False):
 w=raw[:,3];ids=np.ascontiguousarray(np.where((w<.5)[:,None],raw[:,[1,0]],raw[:,:2]),np.int64)
 state=(np.maximum(w,1-w)>.7).astype(int)*2
 idx=np.flatnonzero(ix>=mo[24]);r=ix[idx,None,None]-np.arange(64,0,-1)[None,:,None];j=ids[idx,None,:]
 z=np.where(q['low_observed'][r,j],q['C'][r,j],np.nan)
 ret=np.diff(np.log(z),axis=1);ret[~np.isfinite(ret).all(2)]=np.nan
 sig=np.nanstd(ret,axis=1,ddof=1);state[idx]+=(sig[:,0]>sig[:,1])|(np.isfinite(ret[:,:,0]).sum(1)<42)
 info=np.c_[np.maximum(raw[:,2],1-raw[:,2]),np.maximum(w,1-w),state,raw[:,4]]
 info[ids[:,0]==N,:2]=.5
 keep=np.isin(ix,first) if monthly else np.ones(len(ix),bool)
 clock=ix[keep];pairs=ids[keep];info=info[keep]
 fn=ct.CDLL(str(B.resolve()/'trail.so')).targets
 fn.argtypes=[ct.c_int]*5+[ct.c_void_p]*10+[ct.c_int]*4+[ct.c_void_p]*2;fn.restype=None
 vec=[clock,pairs,info,q['C'],q['low_observed'],q['width'],q['recover'],np.array([0,0,1,3],'i4'),np.zeros(len(clock),'u1'),np.ones(len(clock))]
 assert all(v.flags.c_contiguous for v in vec) and clock.dtype==np.int64
 dst=np.empty((n,2),'i8');wg=np.empty((n,2))
 fn(n,N+2,mo[24],clock[clock>=mo[24]][0],len(clock),*[v.ctypes.data for v in vec],2,0,1,1,dst.ctypes.data,wg.ctypes.data)
 mode=orig['H_E0013_mode'].copy()
 if not monthly:
  np.testing.assert_array_equal(dst,orig['H_E0013_ids']);np.testing.assert_array_equal(wg,orig['H_E0013_weights'])
 else:
  for k in np.setdiff1d(ix,clock):
   if k<mo[27]:continue
   for t in range(k,clock[clock>k][0] if (clock>k).any() else n):
    x=lr[t-63:t,dst[t]];x=x[np.isfinite(x).all(1)]
    mode[t]=len(x)>=45 and (np.ptp(x,axis=0)>0).all() and np.corrcoef(x.T)[0,1]<.7
 return dst,wg,mode,clock
def sostituisci(ids,clock,log,label):
 out=ids.copy()
 for k,end in zip(clock,np.r_[clock[1:],n]):
  if k<mo[26]:continue
  liquid=ok[k]&(med[k]*pc[k,:N]>=1e5)
  for col,j in enumerate(ids[k]):
   if j>=N or liquid[j]:continue
   pool=np.flatnonzero(liquid&mask[k]);pool=pool[~np.isin(pool,out[k])]
   rho=-1.;sub=N
   if len(pool):
    x=lr[k-63:k,j];y=lr[k-63:k,pool]
    rs=pd.DataFrame(y).corrwith(pd.Series(x))
    valid=(np.isfinite(x[:,None])&np.isfinite(y)).sum(0)>=45
    rs=rs.where(valid,-2).fillna(-2).to_numpy();i=rs.argmax();rho=rs[i]
    if rho>=.7:sub=pool[i]
   out[k:end,col]=sub
   log.append((label,d[k],d[k-1],tk[j],tk[sub],rho,sub<N))
 return out
def make(m,raw):
 lib={};log=[]
 for lab in 'RM':
  ids,w,mode,clock=trail(raw,lab=='M')
  sub=sostituisci(ids,clock,log,lab)
  for key in codes:
   filt,r,p,e,s=key
   if r!=lab:continue
   wg=w.copy()
   if p=='1':
    h=(wg>0).all(1);wg[h]=wg[h]*.5+wg[h].sum(1,keepdims=True)*.25
   if e=='1':wg*=.8
   names=sub if filt=='S' else ids
   lib[key]=(names,wg,mode,np.full(n,s=='1'),np.full(n,250000 if filt=='L' else 100000),np.full(n,filt=='D'))
 lib['Ridge']=tuple(orig['R10_UNICA_'+k] for k in ['ids','weights','mode'])+(np.ones(n,bool),np.full(n,100000),np.zeros(n,bool))
 pd.DataFrame(log,columns='regola data noto origine sostituto correlazione trovato'.split()).to_csv(B/f'{m}_sostituzioni.csv',index=False)
 return lib
if __name__=='__main__':
 m=sys.argv[1];raw=init(m);control(m);make(m,raw);print(m,'OK',flush=True)
