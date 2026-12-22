"""Applica le stime di sviluppo di ET185 ed ET186 a tutte le nuove coppie. Nessun aggiornamento dal campione di verifica."""
import sys
sys.path.insert(0,"et195")
from base195 import *
T=R/"tmp202b";O=R/"et202b/out"
sys.path[:0]=[str(R/'et182'),str(R/'et185')]
import model as md,metodi as met
import multiprocessing as mp
train=[i for i in range(1,301) if (i-1)%100<70]
def loadpair(m,h):
 z=np.load(T/f'coppie_{m}_{h}.npz')
 assert np.array_equal(md.market(m).ix,z['ix'])
 return {'D':(z['D'],z['d']),'NO_CLUSTER':(z['N'],z['n'])}
def make(m):
 z=md.market(m);n=z.n
 hs=[0]
 rows=[];ids=[];std=[]
 for h in hs:
  a=loadpair(m,h);md.choices=lambda m,k:a[k]
  paths=[md.path(m,j,'NO_CLUSTER') for j in range(273)]
  ids.append(np.stack([p.ids for p in paths]))
  std.append(np.stack([md.path(m,j,'D').ids for j in range(273)]))
  rows.append(np.stack([md.features(p) for p in paths]))
 ids=np.concatenate(ids);std=np.concatenate(std);features=np.concatenate(rows)
 assert (ids>=0).all() and (std>=0).all()
 np.savez_compressed(T/f'features_{m}.npz',hs=hs,pair=ids,std=std,features=features)
 print('coppie',m,features.shape,flush=True)
def reg(x,y,dates,xt,pair):
 valid=np.isfinite(x).all(-1)&np.isfinite(y)
 if pair:valid=np.broadcast_to(valid.all(2,keepdims=True),valid.shape)
 t=x[valid];b=y[valid];lab=dates[valid];_,i,n=np.unique(lab,return_inverse=True,return_counts=True)
 w=1/n[i]/len(n);mu=w@t;sd=np.sqrt(w@((t-mu)**2));sd[sd<1.e-10]=1.
 a=np.clip((t-mu)/sd,-3,3);v=w@a;q=w@b
 beta=np.linalg.solve(((a-v).T*w)@(a-v)+np.eye(a.shape[1]),((a-v).T*w)@(b-q))
 old=np.clip((a-v)@beta+q,0,1)
 if pair:old=old.reshape(-1,2).max(1);w=w[::2]*2
 # Stesso peso a ciascuna data per il quantile.
 order=np.argsort(old,kind='stable');level=old[order][np.searchsorted(np.cumsum(w[order]),.9)]
 new=np.clip((np.clip((xt-mu)/sd,-3,3)-v)@beta+q,0,1)
 if pair:new[~np.isfinite(new).all(2)]=np.nan
 return new,q,level,len(t),len(n)

def weekly(m):
 z=md.market(m);q=z.q;raw=np.load(R/f'tmp/prices_{m}.npz')['close'][-z.n:]
 ev=pd.read_csv(R/f'et186/out/calendario_{m}.csv');ks=ev.k.to_numpy();ex=np.flatnonzero(ev.extra);mon=ev.clock.to_numpy()
 dt=pd.DatetimeIndex(ev.lettura);mo=dt.to_period('M')
 grant=(mo==pd.DatetimeIndex(ev.pianoAttivo).to_period('M'))&(mo==(dt+pd.Timedelta(days=7)).to_period('M'))&ev.primario.to_numpy()&ev.extra.to_numpy()
 old=np.load(R/f'tmp186/input_{m}.npz')
 assert np.array_equal(ks,old['ks'])
 fc=np.load(T/f'features_{m}.npz');hs=fc['hs'];pi=np.searchsorted(z.ix,ks,side='right')-1
 a=fc['pair'][:,pi];b=fc['std'][:,pi]
 np.testing.assert_array_equal(a[:91],old["id"][idx,:,:2])
 frame=pd.DataFrame(np.log(np.where((raw>0)&q['low_observed'][:,:z.cash],raw,np.nan)))
 result=[]
 for col in [frame.diff(5),frame.diff(21),frame.diff(63),frame.diff().rolling(21,min_periods=18).std(),frame-frame.rolling(21,min_periods=18).max()]:
  result.append(col.to_numpy()[ks-1])
 full=np.stack(result,-1);bm=full[:,list(q['tickers']).index(q['bm'].item())]
 u=full[np.arange(len(ks))[None,:,None],np.minimum(a,z.cash-1)];u[a==z.cash]=np.nan;avg=(u[:,:,0]+u[:,:,1])/2
 U=np.concatenate([u,u-avg[:,:,None,:],np.broadcast_to(bm[None,:,None,:],u.shape)],-1)
 xu=old['U'][:,:,:2];yu=old['Y'][:,:,1:3]
 np.testing.assert_array_equal(U[:91],xu[idx])
 pred=np.full(a.shape,np.nan);thr=np.full(len(ks),np.nan)
 for month in range(met.START,met.START+34):
  first=np.flatnonzero(z.days.to_period('M').asi8==month)[0];take=ks+5<first;te=(mon==month)&grant
  if not te.any():continue
  assert ks[take].max()+5<first<=ks[te].min()
  lab=np.broadcast_to(ks[take][None,:,None],(len(train),take.sum(),2))
  yh,_,cut,_,_=reg(xu[train][:,take],yu[train][:,take],lab,U[:,te],True)
  pred[:,te]=yh;thr[te]=cut
 flags=np.where((pred.max(-1)>thr)&(pred[:,:,0]!=pred[:,:,1]),np.where(pred[:,:,0]>pred[:,:,1],a[:,:,0]+1,a[:,:,1]+1),0)
 assert not flags[:,~grant].any() and not flags[(a==z.cash).any(2)].any()
 same=(np.sort(a,axis=-1)==np.sort(b,axis=-1)).all(-1)
 out=np.zeros((len(a),2,z.n),np.int32)
 out[:,0,ks]=np.where(same,flags,0);out[:,1,ks]=flags
 np.testing.assert_array_equal(out[:91],np.load(R/f'tmp192/piani_{m}.npz')['alert'])
 np.savez_compressed(T/f'avvisi_{m}.npz',alert=out,ks=ks,pred=pred[:,grant],cut=thr[grant],dates=ks[grant],hs=hs)
 print('avvisi',m,out.shape,flush=True)
def din():
 a=np.load(R/'tmp185/coppie_train.npz');x=a['x']
 assert a['r'].tolist()==train
 u=np.load(R/'tmp185/coppie_valid.npz');assert np.array_equal(u['r'],idx)
 y=u['x'];parts=[];ranges=[];off=0
 for i,m in enumerate(areas):
  z=np.load(T/f'features_{m}.npz');feat=z['features'];hs=z['hs']
  orig=y[:,y[0,:,11]==i]
  np.testing.assert_array_equal(feat[:91],orig[:,:,:6])
  # Solo calendario, area e attributi noti delle nuove righe. Le colonne con esiti sono escluse dal fit.
  block=np.full((len(feat),feat.shape[1],24),np.nan)
  block[:,:,:6]=feat
  for k in (9,10,11,16,17,18):block[:,:,k]=orig[0,:,k]
  block[:,:,12]=.5;block[:,:,13]=0
  b=block.reshape(-1,24);parts.append(b);ranges.append((m,off,off+len(b),feat.shape[:2],hs));off+=len(b)
 y2=np.concatenate(parts);n=x.shape[1];r=(-len(y2))%n
 if r:y2=np.concatenate((y2,y2[:r]))
 dat=np.concatenate([x,y2.reshape(-1,n,24)])
 p,logs=met.forecast(dat,len(train));w=met.policies(dat[len(train):],p[len(train):])[:,met.DINAM.index('DIN')].reshape(-1)
 logs.to_csv(O/'cronologia.csv',index=False,float_format='%.12g')
 for m,i,j,shape,hs in ranges:
  ww=w[i:j].reshape(shape)
  ref=np.load(R/'tmp185/segnali_valid.npz')['w'][:,met.DINAM.index('DIN')][:,y[0,:,11]==areas.index(m)]
  np.testing.assert_array_equal(ww[:91],ref)
  np.savez_compressed(T/f'pesi_{m}.npz',hs=hs,w=ww,pred=p[len(train):].reshape(-1,20)[i:j,10:].reshape(*shape,10))
  print('pesi',m,ww.shape,flush=True)
if __name__=='__main__':
 with mp.get_context('fork').Pool(3) as pool:
  pool.map(make,areas)
  pool.map(weekly,areas)
 din()
