"""Solo controllo aggiuntivo 2023. Ricalibrazione progressiva DIN e O_7. Replica 2024+."""
import numpy as np,pandas as pd,sys,ctypes as ct,subprocess
from pathlib import Path
eq=np.testing.assert_array_equal
T=Path('tmp11');O=Path('eq11')
z=dict(np.load('tmp201/piani_TR.npz'));q=dict(np.load('tmp/prices_TR.npz'))
q={k:np.ascontiguousarray(v) for k,v in q.items()}
days=pd.DatetimeIndex(q['dates']);ix=z['ix'];r=z['r'][:91];n=len(days)
train=[i for i in range(1,301) if (i-1)%100<70];assert set(train).isdisjoint(r)
src=Path('et185/metodi.py').read_text()
# Tenere le stesse finestre di stima e iniziare l'incertezza e l'uso dei segnali nel 2023.
code=src[src.index('def pesi('):].replace('if q>=START:', 'if q>=START-12:').replace('month<START]', 'month<START-12]').replace('(month>=START)&valid','(month>=START-12)&valid')
START=pd.Period('2024-01','M').ordinal;AREE=['USA','EU','TR']
exec(code)
fitd=np.load('tmp185/coppie_train.npz');eq(fitd['r'],train)
valid=np.load('tmp185/coppie_valid.npz');eq(valid['r'],r)
vx=valid['x'].copy();sub=vx[0,:,11]==2
# Predittori, area e calendario della validazione. Esiti e prior esclusi.
vx[:,:,[6,7,8,14,15,19,20,21,22,23]]=np.nan;vx[:,:,12]=.5;vx[:,:,13]=0
fd=np.concatenate((fitd['x'],vx))
# Le colonne ausiliarie 12 e 13 di ET185 prima del 2024 non esistono. DIN non le legge.
fd[:,:,12]=.5;fd[:,:,13]=0
pr,logs=forecast(fd,len(train));assert (logs.ultimoEsito<=logs.cutoff).all() and (logs.cutoff<logs.trimestre+'-01').all()
logs.to_csv(O/'din.csv',index=False)
w=policies(vx,pr[len(train):])[:,7][:,sub]
start=days.searchsorted('2022-01-03');mid=days.searchsorted('2023-01-01');last=days.searchsorted('2024-01-01')
test=ix>=start;sw=ix[test]>=last
old=np.load('tmp201/pesi_TR.npz')['w'][:91]
eq(w[:,sw],old[:,sw]);assert (w[:,ix[test]<mid]==.5).all()
f=np.load('tmp201/features_TR.npz');pairs=f['pair'][:91];std=f['std'][:91]
eq(vx[:,sub,:6],f['features'][:91])
# Ricostruzione delle due serie di pesi con identico selettore di ET182.
subprocess.run(['g++','-O3','-ffp-contract=off','-fPIC','-shared','-std=c++17','et182/trail.cpp','-o','tmp11/trail.so'],check=True)
fn=ct.CDLL('tmp11/trail.so').targets
i=ct.c_int;v=ct.c_void_p
fn.argtypes=[i]*5+[v]*10+[i]*4+[v]*2;fn.restype=None
a=np.load('tmp201/coppie_TR_0.npz')['N'][:91]
ids0=np.ascontiguousarray(pairs,dtype=np.int64)
zero=np.zeros(len(ix),np.uint8);one=np.ones(len(ix));digits=np.zeros(4,np.int32)
def targets(W):
 out=np.empty((91,n,2),np.int64);wt=np.empty_like(out,dtype=float)
 for j in range(91):
  info=np.column_stack([np.maximum(a[j,:,2],1-a[j,:,2]),np.maximum(a[j,:,3],1-a[j,:,3]),np.zeros(len(ix)),a[j,:,4]])
  info[ids0[j,:,0]==1848,:2]=.5;info[test,1]=W[j]
  fn(n,1850,start,ix[test][0],len(ix),*[t.ctypes.data for t in (ix,ids0[j],info,q['C'],q['low_observed'],q['width'],q['recover'],digits,zero,one)],2,0,1,1,out[j].ctypes.data,wt[j].ctypes.data)
 return out,wt
ids,ref=targets(old);eq(ids,z['ids'][:91,4]);eq(ref,z['w'][:91,4])
ids,wt=targets(w);eq(ids,z['ids'][:91,4]);eq(wt[:,last:],ref[:,last:])
# O_7. Stima sulle sole etichette con chiusura prima dell'inizio del mese.
code=Path('et201/pesi201.py').read_text()
exec(code[code.index('def reg('):code.index('def weekly(')])
ev=pd.read_csv('et186/out/calendario_TR.csv');ks=ev.k.to_numpy();mon=ev.clock.to_numpy()
assert (ev.chiusura<ev.lettura).all()
mo=pd.DatetimeIndex(ev.lettura).to_period('M')
grant=(mo==pd.DatetimeIndex(ev.pianoAttivo).to_period('M'))&(mo==(pd.DatetimeIndex(ev.lettura)+pd.Timedelta(days=7)).to_period('M'))&(ev.primario.to_numpy()|(mo.year==2023))&ev.extra.to_numpy()
raw=np.load('tmp186/input_TR.npz');eq(raw['ks'],ks);pi=ix.searchsorted(ks,side='right')-1
u=pairs[:,pi];b=std[:,pi];eq(raw['id'][r,:,:2],u)
X=raw['U'][:,:,:2];Y=raw['Y'][:,:,1:3]
pred=np.full(u.shape,np.nan);thr=np.full(len(ks),np.nan);log=[]
for month in range(START-12,START+34):
 first=np.flatnonzero(days.to_period('M').asi8==month)[0]
 take=ks+5<first;te=(mon==month)&grant
 if not te.any():continue
 assert ks[take].max()+5<first<=ks[te].min()
 lab=np.broadcast_to(ks[take][None,:,None],(len(train),take.sum(),2))
 yh,_,cut,nn,nk=reg(X[train][:,take],Y[train][:,take],lab,X[r][:,te],True)
 pred[:,te]=yh;thr[te]=cut
 log.append([days[first],days[ks[take].max()+5],days[ks[te].min()],nn,nk,cut])
flags=np.where((pred.max(-1)>thr)&(pred[:,:,0]!=pred[:,:,1]),np.where(pred[:,:,0]>pred[:,:,1],u[:,:,0]+1,u[:,:,1]+1),0)
same=(np.sort(u,axis=-1)==np.sort(b,axis=-1)).all(-1)
alerts=np.zeros((91,2,n),np.int32)
alerts[:,0,ks]=np.where(same,flags,0);alerts[:,1,ks]=flags
eq(alerts[:,:,last:],z['alert'][:91,:,last:])
assert sum(pd.DatetimeIndex([r[0] for r in log]).year==2023)>=10
pd.DataFrame(log,columns='mese ultimo_esito prima_lettura righe date soglia'.split()).to_csv(O/'o7.csv',index=False)
np.savez_compressed(T/'anticipati.npz',w=wt,alert=alerts)
print('OK. 2023',np.sum(w!=old),'pesi diversi',np.count_nonzero(alerts[:,:,:last]),'avvisi',np.count_nonzero(alerts[90,:,:last]),'sul catalogo')
