"""Verifica indipendente EQ15. Ricostruisce gennaio 2024 soltanto sui dati ammessi e congela i parametri. Nessuna ottimizzazione."""
from pathlib import Path
import numpy as np,pandas as pd,ctypes as ct,subprocess
from scipy.special import softmax
from types import SimpleNamespace as NS
def part(f,a,b=None):
 s=Path(f).read_text();return s[s.index(a):s.index(b) if b else None]
eq=np.testing.assert_array_equal
def near(x,y):
 np.testing.assert_allclose(x,y,atol=1e-10,rtol=0,equal_nan=True)
 return float(np.nanmax(abs(x-y)))
z=dict(np.load('tmp201/piani_TR.npz'));q={k:np.ascontiguousarray(v) for k,v in np.load('tmp/prices_TR.npz').items()}
days=pd.DatetimeIndex(q['dates']);ix=z['ix'];r=z['r'][:91];n=len(days)
train=[i for i in range(1,301) if (i-1)%100<70];assert set(train).isdisjoint(r)
start=days.get_loc('2022-01-03');last=days.get_loc('2024-01-02');end=days.searchsorted('2024-02-01')
p=pd.read_csv('et12/dati/piani.csv',parse_dates=['date','prior','known']).query("market=='TR' and date<'2026-11-02'")
eq(days[ix],p.date);cut=days.searchsorted(p[['prior','known']].min(axis=1),side='right')-1
assert np.all(cut<ix)
arr=np.load('inputs/Perseo_F29/frozen/corrette/TR.npz');i0=pd.DatetimeIndex(arr['dates']).get_loc(days[0]);eq(arr['dates'][i0:i0+n],days)
c=arr['close'][i0-70:i0+n];o=arr['open'][i0-70:i0+n];lo=arr['low'][i0-70:i0+n]
full=np.where(np.isfinite(lo),c,np.nan)
full[70:]=np.where(q["low_observed"][:,:1848],q["C"][:,:1848],np.nan)
o[70:]=np.where(q["observed"][:,:1848],q["O"][:,:1848],np.nan)
a=np.load('tmp201/coppie_TR_0.npz')['N'][:91]
fc=np.load('tmp201/features_TR.npz');pairs=fc['pair'][:91];std=fc['std'][:91];test=ix>=start
ids0=np.ascontiguousarray(pairs,dtype=np.int64)
rows=(cut[:,None]+70-np.arange(63,-1,-1))[:,:,None]
feat=[]
for j in range(91):
 cols=ids0[j,1:,None,:]
 cl=full[rows[1:],cols];op=o[rows[1:],cols][:,1:]
 lr=np.log(cl[:,1:]/cl[:,:-1])
 bal=np.log(cl[:,1:]/op)-np.log(op/cl[:,:-1])
 ok=((cl[:,:-1]>0)&(cl[:,1:]>0)&(op>0)).all(axis=2)
 diff=np.where(ok,lr[:,:,1]-lr[:,:,0],np.nan);b=np.where(ok,bal[:,:,1]-bal[:,:,0],np.nan)
 s=diff[:,-21:];nv=ok.sum(1);ns=ok[:,-21:].sum(1)
 scale=np.nanstd(diff,axis=1,ddof=1);vol=np.nanstd(np.where(ok[:,:,None],lr,np.nan),axis=1,ddof=1)
 f=np.column_stack((np.nansum(s,axis=1)/(scale*np.sqrt(ns)),np.nansum(diff,axis=1)/(scale*np.sqrt(nv)),np.nansum(b[:,-21:],axis=1)/(scale*np.sqrt(ns)),np.nanmean(np.sign(s),axis=1),np.log(vol[:,1]/vol[:,0]),np.maximum(a[j,1:,3],1-a[j,1:,3])>.7))
 f[(nv<48)|(ns<16)|(scale<1e-12)|(vol.min(1)<1e-12)]=np.nan
 feat.append(np.vstack([np.full(6,np.nan),f]))
feat=np.stack(feat);near(feat[:,test],fc['features'][:91])
# Per il solo trimestre di gennaio 2024 valutare tutte le righe della verifica.
START=pd.Period('2024-01','M').ordinal;AREE=['USA','EU','TR']
code=part('et185/metodi.py','def pesi(').replace('START+34','START+1').replace('te=plan&valid','te=(plan|(~main&(q==START)))&valid').replace('g[month<START]=np.nan','g[main]=np.nan').replace(' assert np.isfinite(g[(month>=START)&valid]).all()','')
code=code.replace(' out=prior-av@beta',' states.append((mu,s,prior-av@beta,beta))\n out=prior-av@beta')
states=[];exec(code)
tr=np.load('tmp185/coppie_train.npz');eq(tr['r'],train)
d=tr['x'].copy();d[:,(d[0,:,9]>=START+3),:]=np.nan
# Placeholders: no 2024 outcomes, no eligibility after 29 Dec 2023.
d[d[:,:,18]>pd.Timestamp('2023-12-29').toordinal(),6:9]=np.nan;d[d[:,:,18]>pd.Timestamp('2023-12-29').toordinal(),20:]=np.nan
v=np.full((91,len(ix),24),np.nan);v[:,:,:6]=feat;v[:,:,11]=2;v[:,:,9]=days[ix].to_period('M').asi8
v[:,:,16]=[x.toordinal() for x in days[ix]];v[:,:,17]=[x.toordinal() for x in days[np.maximum(cut,0)]]
v[:,:,12:14]=[.5,0]
flat=v.reshape(-1,24);pad=(-len(flat))%d.shape[1];extra=np.vstack([flat,flat[:pad]]).reshape(-1,d.shape[1],24)
pr,logs=forecast(np.concatenate([d,extra]),210)
assert (logs.ultimoEsito<=logs.cutoff).all() and logs.cutoff.max()=='2023-12-29'
pred=pr[210:].reshape(-1,20)[:len(flat)].reshape(91,len(ix),20);pred[~np.isfinite(pred[:,:,10])]=np.nan
w=policies(v,pred)[:,7];orig=np.load('tmp201/pesi_TR.npz');jan=(ix>=last)&(ix<end)
quarter=(ix>=last)&(ix<days.searchsorted("2024-04-01"));near(pred[:,quarter,10:],orig["pred"][:91,quarter[test]]);eq(w[:,quarter],orig["w"][:91,quarter[test]])
e1=near(pred[:,jan,10:],orig['pred'][:91,jan[test]]);eq(w[:,jan],orig['w'][:91,jan[test]])
print('DIN',e1,logs.tail(1),flush=True)
exec(part('eq11/maturazione.py','subprocess.run','ids,ref=targets'))
ids,ref=targets(orig['w'][:91]);eq(ids,z['ids'][:91,4]);eq(ref,z['w'][:91,4])
# Le regole di esecuzione restano quelle storiche, comprese le soglie temporali del trailing.
exec(part('eq11/maturazione.py','def targets(','ids,ref=targets').replace('info[test,1]=W[j]','info[1:,1]=W[j,1:]'))
start=0;test=ix>0
ids,wt=targets(w);eq(ids,z['ids'][:91,4]);eq(wt[:,ix[jan][0]:end],ref[:,ix[jan][0]:end])
ev=pd.read_csv('et186/out/calendario_TR.csv');raw=np.load('tmp186/input_TR.npz');eq(raw['ks'],ev.k)
wk=days.to_period('W-SUN');ks=np.arange(1,n-1);ks=ks[(wk[ks]!=wk[ks-1])|np.isin(ks,ix)]
pi=ix.searchsorted(ks,side='right')-1;mo=days[ks].to_period('M')
grant=(mo==days[ix[pi]].to_period('M'))&(mo==(days[ks]+pd.Timedelta(days=7)).to_period('M'))&(ks!=ix[pi])
u=pairs[:,pi];b=std[:,pi]
frame=pd.DataFrame(np.log(full))
F=np.stack([x.values[ks+69] for x in [frame.diff(5),frame.diff(21),frame.diff(63),frame.diff().rolling(21,min_periods=18).std(),frame-frame.rolling(21,min_periods=18).max()]],-1)
U=F[np.arange(len(ks))[None,:,None],u]
xt=np.concatenate([U,U-U.mean(2,keepdims=True),np.broadcast_to(F[:,list(q['tickers']).index(q['bm'].item())][None,:,None,:],U.shape)],-1)
k0=raw['ks'];take=k0+5<last;lab=np.broadcast_to(k0[take][None,:,None],(210,take.sum(),2))
assert max(k0[take])+5<last
exec(part('et201/pesi201.py','def reg(','def weekly(').replace(' return new,q',' np.savez("tmp12/param_O7.npz",mu=mu,sd=sd,v=v,beta=beta,q=q,level=level)\n return new,q'))
yh,_,level,nn,nk=reg(raw['U'][train][:,take,:2],raw['Y'][train][:,take,1:3],lab,xt,True)
old=np.load('tmp201/avvisi_TR.npz');jj=(ks>=last)&(ks<end)&grant
eq(ks[jj],old['dates'][old['dates']<end]);e2=near(yh[:,jj],old['pred'][:91,old['dates']<end]);near(level,old['cut'][old['dates']<end])
flags=np.where(grant&(yh.max(-1)>level)&(yh[:,:,0]!=yh[:,:,1]),np.where(yh[:,:,0]>yh[:,:,1],u[:,:,0]+1,u[:,:,1]+1),0)
same=(np.sort(u,axis=-1)==np.sort(b,axis=-1)).all(-1)
alerts=np.zeros((91,2,n),np.int32);alerts[:,0,ks]=np.where(same,flags,0);alerts[:,1,ks]=flags
eq(alerts[:,:,last:end],z['alert'][:91,:,last:end])
print('O7',level,e2,days[k0[take].max()+5],flush=True)
exec(part('et12/code/stima08.py','PRE=[','def features'))
exec(part('et12/code/stima08.py','def predict(','def build('))
BASE=.055
model=NS(BEGIN=days[0],PRE=PRE,CLASSES=CLASSES,predict=predict)
exec(part('et182/prices.py','def brake(','def check('))
par=pd.read_csv('eq15/D2_parametri.csv',parse_dates=['month'],float_precision='round_trip').query("model=='pre'").set_index(['month','feature'])
D=par.loc['2024-01-01'];ql=q.copy()
brake(ql,pd.concat([D]*83,keys=pd.date_range('2020-01-01',periods=83,freq='MS')))
eq(ql['dist'][last:end],q['dist'][last:end])
np.savez_compressed('tmp12/param_DIN.npz',**{str(i)+'_'+k:x for i,row in enumerate(states) for k,x in zip(['mu','s','alpha','beta'],row)})
logs.to_csv('eq15/tagli.csv',index=False)
np.savez_compressed('tmp12/fissoK.npz',w=wt,alert=alerts,dist=ql['dist'])
start=days.get_loc('2022-01-03');test=ix>=start
_,wt0=targets(w);np.savez_compressed('tmp12/fissoF.npz',w=wt0,alert=alerts,dist=ql['dist'])
print('OK',jan.sum(),jj.sum(),len(states),np.sum(w!=.5),np.count_nonzero(alerts))
