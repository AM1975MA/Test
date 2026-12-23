"""Ricostruzione distinta dei parametri di gennaio 2024. Un solo vintage."""
from pathlib import Path
import numpy as np,pandas as pd,sys,ctypes as ct,subprocess
from types import SimpleNamespace as NS
sys.path[:0]=['.','et185']
from prova import rettifiche
from metodi import pesi,policies,START
T=Path('tmp15')
z=dict(np.load('tmp201/piani_TR.npz'));q={k:np.ascontiguousarray(v) for k,v in np.load(T/'prices_TR.npz').items()}
days=pd.DatetimeIndex(q['dates']);ix=z['ix'];r=z['r'][:91];n=len(days)
train=[i for i in range(1,301) if (i-1)%100<70];assert set(train).isdisjoint(r)
f=np.load('tmp201/features_TR.npz');pairs=f['pair'][:91];std=f['std'][:91]
a=np.load('tmp201/coppie_TR_0.npz')['N'][:91]
# Primo piano vuoto. Indicatori con la preistoria su Q.
raw=rettifiche.carica('TR');dt=pd.DatetimeIndex(raw['dates'])
par=pd.read_csv('et12/dati/piani.csv',parse_dates=['date','prior','known']).query("market=='TR' and date<'2026-11-02'")
assert days[ix].equals(pd.DatetimeIndex(par.date))
cut=dt.searchsorted(par[['prior','known']].min(axis=1),side='right')-1
assert (dt[cut]<days[ix]).all()
src=Path('et182/model.py').read_text()
exec(src[src.index('def features('):src.index('def learn(')])
zz=NS(q=dict(C=raw['close'],O=raw['open'],observed=np.isfinite(raw['open']),low_observed=np.isfinite(raw['low'])),test=ix>0,cut=cut)
feat=np.stack([features(NS(z=zz,ids=pairs[j],info=np.maximum(a[j,:,2:4],1-a[j,:,2:4]))) for j in range(91)])
np.testing.assert_allclose(feat[:,-78:],f['features'][:91],atol=1.e-12,rtol=0)
d=np.load('tmp185/coppie_train.npz')['x'].reshape(-1,24)
sel=np.isfinite(d[:,list(range(8))+[20,21,22,23]]).all(1)&(d[:,10]<START)&(d[:,18]<=pd.Timestamp('2023-12-29').toordinal())
t=d[sel];wt=pesi(t)
assert [sum(t[:,11]==h) for h in range(3)]==[4830,4715,6657]
assert t[:,18].max()==pd.Timestamp('2023-12-05').toordinal()
state={}
def ridge(tag,x,y,w):
 w=w/w.sum();mu=w@x;s=np.sqrt(w@((x-mu)**2));s[s<1e-10]=1
 h=np.clip((x-mu)/s,-3,3);av=w@h;prior=w@y;u=h-av
 beta=np.linalg.solve((u.T*w)@u+np.eye(x.shape[1]),(u.T*w)@(y-prior))
 for k,v in zip(['mu','s','av','prior','beta'],[mu,s,av,prior,beta]):state[tag+'_'+k]=v
 return mu,s,av,prior,beta
def base(tag,t,w):
 return ridge(tag,t[:,:6],t[:,[6,7,20,21,22,23]],w)
def estimate(tag,t,w):
 w=w.copy()
 for h in range(3):w[t[:,11]==h]/=w[t[:,11]==h].sum()
 take=t[:,11]==2
 return base(tag+'B',t,w),base(tag+'T',t[take],w[take])
def apply(mod):
 mu,s,av,prior,beta=mod
 out=prior-av@beta+np.clip((feat-mu)/s,-3,3)@beta
 out[:,:,0]=np.clip(out[:,:,0],0,1)
 return out
def combined(mod):return (apply(mod[0])+apply(mod[1]))*.5
H=combined(estimate('main',t,wt));sub=[];qq=t[:,9].astype(int)//3
for h in np.unique(qq):
 ok=qq!=h;sub.append(combined(estimate('ex'+str(h),t[ok],wt[ok]))[:,:,2:])
pred=np.full((*feat.shape[:2],20),np.nan);pred[:,:,12:16]=H[:,:,2:]
pred[:,:,16:20]=np.std(sub,axis=0)*np.sqrt(len(sub)-1)
cal=pd.read_csv('eq11/din.csv',float_precision='round_trip').query("trimestre=='2024-01' and area=='TR'").iloc[0]
state['cal']=np.array([cal.ibP,cal.slopeP,cal.ibV,cal.slopeV])
pred[:,:,10]=np.clip(.5+cal.ibP+cal.slopeP*(H[:,:,0]-.5),0,1)
pred[:,:,11]=cal.ibV+cal.slopeV*H[:,:,1]
pred[:,:,0]=pred[:,:,10]
w=policies(None,pred)[:,7]
old=np.load('tmp201/pesi_TR.npz')
quarter=(days[ix[1:]].to_period('Q')=='2024Q1')
pp=pred[:,quarter,10:];target=old['pred'][:91,quarter[-78:]]
np.testing.assert_allclose(pp,target,rtol=0,atol=1.e-12)
np.testing.assert_array_equal(w[:,quarter],old['w'][:91,quarter[-78:]])
print('DIN',pp.shape,np.nanmax(abs(pp-target)),flush=True)
# Ripartizione dei pesi di X dal primo piano utile.
start=0;test=ix>0
eq=np.testing.assert_array_equal
src=Path('eq11/maturazione.py').read_text()
exec(src[src.index("subprocess.run("):src.index('ids,ref=targets')].replace('tmp11/','tmp15/'))
ids,wt=targets(w);eq(ids,z['ids'][:91,4])
# O_7. Una sola stima, taglio al 2 gennaio 2024, etichette a cinque sedute già realizzate.
u=np.load('tmp186/input_TR.npz')
k=u['ks'];take=k+5<days.get_loc('2024-01-02')
assert days[k[take].max()+5]==pd.Timestamp('2023-12-27')
x=u['U'][train][:,take,:2];y=u['Y'][train][:,take,1:3]
valid=(np.isfinite(x).all(-1)&np.isfinite(y)).all(-1)
mask=np.repeat(valid[:,:,None],2,axis=2)
lab=np.broadcast_to(k[take][None,:,None],mask.shape)[mask]
_,i,cnt=np.unique(lab,return_inverse=True,return_counts=True)
v=1/cnt[i]/len(cnt)
assert len(i)==45544 and len(cnt)==132
mu,s,av,prior,beta=ridge('o7',x[mask],y[mask],v)
def score(X):return np.clip((np.clip((X-mu)/s,-3,3)-av)@beta+prior,0,1)
oldscore=score(x[mask]).reshape(-1,2).max(1);order=np.argsort(oldscore,kind='stable')
th=oldscore[order][np.searchsorted(np.cumsum(v[::2][order]*2),.9)];state['threshold']=th
week=days.to_period('W-SUN');ks=np.arange(1,n-1)
ks=ks[(week[ks]!=week[ks-1])&~np.isin(ks,ix)]
pi=np.searchsorted(ix,ks,side='right')-1
mo=days[ks].to_period('M')
ok=(mo==days[ix[pi]].to_period('M'))&(mo==(days[ks]+pd.Timedelta(days=7)).to_period('M'))
ks=ks[ok];pi=pi[ok]
j=dt.get_loc(days[0]);cl=raw['close'][j-70:j+n];lo=raw['low'][j-70:j+n]
frame=pd.DataFrame(np.log(np.where((cl>0)&np.isfinite(lo),cl,np.nan)))
full=np.stack([col.to_numpy()[ks+69] for col in [frame.diff(5),frame.diff(21),frame.diff(63),frame.diff().rolling(21,min_periods=18).std(),frame-frame.rolling(21,min_periods=18).max()]],-1)
aa=pairs[:,pi];bb=std[:,pi]
v=full[np.arange(len(ks))[None,:,None],aa];bm=full[:,list(q['tickers']).index(q['bm'].item())]
U=np.concatenate([v,v-v.mean(2,keepdims=True),np.broadcast_to(bm[None,:,None,:],v.shape)],-1)
p=score(U);p[~np.isfinite(p).all(2)]=np.nan
ref=np.load('tmp201/avvisi_TR.npz');jan=days[ks].to_period('M')=='2024-01'
jan0=days[ref['dates']].to_period('M')=='2024-01'
eq(ks[jan],ref['dates'][jan0]);np.testing.assert_allclose(p[:,jan],ref['pred'][:91,jan0],atol=1e-12,rtol=0)
assert max(abs(ref['cut'][jan0]-th))<1e-12
flags=np.where((p.max(-1)>th)&(p[:,:,0]!=p[:,:,1]),np.where(p[:,:,0]>p[:,:,1],aa[:,:,0]+1,aa[:,:,1]+1),0)
same=(np.sort(aa,axis=-1)==np.sort(bb,axis=-1)).all(-1)
alerts=np.zeros((91,2,n),np.int32)
alerts[:,0,ks]=np.where(same,flags,0);alerts[:,1,ks]=flags
eq(alerts[:,:,ks[jan]],z['alert'][:91,:,ks[jan]])
print('O7',p[:,jan].shape,th,np.nanmax(abs(p[:,jan]-ref['pred'][:91,jan0])),flush=True)
np.savez_compressed(T/'parametri.npz',**state)
np.savez_compressed(T/'fissi.npz',w=wt,alert=alerts,din=w,pred=pred[:,:,10:],ks=ks,p=p,ix=ix[1:])
