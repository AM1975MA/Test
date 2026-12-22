"""EQ02. O_7, applicazione di DIN e Freno, piani immutati per il broker D2."""
import sys,os
from pathlib import Path
import numpy as np,pandas as pd
sys.path.insert(0,'stock')
import pesi as p
from passivi import d,first,m
T=Path('tmp02');O=Path('eq02/out')

def fit(parts,test,local):
    # Per dominio ogni data pesa allo stesso modo. Ogni coppia ha due righe.
    units=[]
    for a,y,k in parts:
        ok=(np.isfinite(a).all((2,3))&np.isfinite(y).all(2))
        x=a[ok].reshape(-1,15);b=y[ok].ravel()
        dates=np.repeat(np.broadcast_to(k,ok.shape)[ok],2)
        _,ix,n=np.unique(dates,return_inverse=True,return_counts=True)
        weights=1/n[ix]/len(n)/len(parts)
        units.append((x,b,weights))
    x,b,w=map(np.concatenate,zip(*units))
    assert np.isclose(w.sum(),1)
    mu=w@x;sd=np.sqrt(w@(x-mu)**2);sd[sd<1e-10]=1.
    z=np.clip((x-mu)/sd,-3,3);v=w@z;q=w@b
    beta=np.linalg.solve(((z-v).T*w)@(z-v)+np.eye(15),((z-v).T*w)@(b-q))
    def predict(t):return np.clip((np.clip((t-mu)/sd,-3,3)-v)@beta+q,0,1)
    return predict(test),predict(local)
def weekly(tag,dev,z,ar,br):
    ev=pd.read_csv('et186/out/calendario_USA.csv')
    ks=ev.k.to_numpy(); mo=d[ks].to_period('M')
    assert (d[ks]==pd.to_datetime(ev.lettura)).all()
    pi=np.searchsorted(dev['ix'],ks,side='right')-1
    grant=(mo==pd.DatetimeIndex(ev.pianoAttivo).to_period('M'))&(mo==(d[ks]+pd.Timedelta(days=7)).to_period('M'))&ev.primario.to_numpy()&ev.extra.to_numpy()&(ks>=first)
    q=z.q
    x=pd.DataFrame(np.log(np.where(q['low_observed'][:,:z.cash],q['close'],np.nan)))
    f=np.stack([a.to_numpy()[ks-1] for a in [x.diff(5),x.diff(21),x.diff(63),x.diff().rolling(21,min_periods=18).std(),x-x.rolling(21).max()]],-1)
    ids=dev['N'][:,pi.clip(min=0),:2].astype(int)
    flip=dev['N'][:,pi.clip(min=0),3]<.5
    ids[flip]=ids[flip][:,::-1]
    aa=ar[:,np.searchsorted(z.ix,ks[grant],side='right')-1]
    bb=br[:,np.searchsorted(z.ix,ks[grant],side='right')-1]
    np.testing.assert_array_equal(aa,ids[:,grant])
    assert (ids<1000).all()
    u=f[np.arange(len(ks))[None,:,None],ids]
    bm=f[:,1000]
    U=np.concatenate([u,u-u.mean(2,keepdims=True),np.broadcast_to(bm[None,:,None],u.shape)],axis=-1)
    j=ids[0];r=q['O'][(ks+5)[:,None],j]/q['O'][ks[:,None],j]-1
    y=np.where(np.isfinite(r).all(1)[:,None],(r>0)&(r-r[:,::-1]>.03),np.nan)
    ok=q['observed'][(ks+5)[:,None],j]&q['observed'][ks[:,None],j]
    y[~ok.all(1)]=np.nan
    pred=np.full(aa.shape,np.nan);thr=np.full(grant.sum(),np.nan);log=[]
    if tag=='C':
        src=np.load('tmp186/input_USA.npz');np.testing.assert_array_equal(src['ks'],ks)
        etx=src['U'][p.ref.train,:,:2];ety=src['Y'][p.ref.train,:,1:3]
    for month in mo[grant].unique():
        k0=np.flatnonzero(d.to_period('M')==month)[0]
        take=(ks+5<k0)&(pi>=0)
        use=take&np.isfinite(U[0]).all((1,2))&np.isfinite(y).all(1)
        local=U[0,use];a=[(local[None],y[None,use],ks[use])]
        test=U[:,grant&(mo==month)]
        te=mo[grant]==month
        est,ref=fit(a,test,local)
        if tag=='C':
            common,base=fit(a+[(etx[:,take],ety[:,take],ks[take])],test,local)
            est=(est+common)*.5;ref=(ref+base)*.5
        level=np.quantile(ref.max(1),.90,method='inverted_cdf')
        pred[:,te]=est;thr[te]=level
        assert ks[take].max()+5<k0
        log.append(dict(mese=str(month),ultimo=d[ks[take].max()+5],giorni_azioni=use.sum(),giorni_ETF=take.sum() if tag=='C' else 0,soglia=level))
    flags=np.where((pred.max(-1)>thr)&(pred[:,:,0]!=pred[:,:,1]),np.where(pred[:,:,0]>pred[:,:,1],aa[:,:,0]+1,aa[:,:,1]+1),0)
    same=(np.sort(aa,axis=-1)==np.sort(bb,axis=-1)).all(-1)
    out=np.zeros((len(aa),4,len(d)),np.int32)
    out[:,1,ks[grant]]=np.where(same,flags,0);out[:,2,ks[grant]]=flags
    pd.DataFrame(log).to_csv(O/f'o7_{tag}.csv',index=False)
    np.savez_compressed(T/f'o7_{tag}.npz',pred=pred,thr=thr,ids=aa,ks=ks[grant])
    return out,None

def make(tag):
    temp=T/tag;temp.mkdir(exist_ok=True)
    ref=dict(np.load('tmpstock/rank.npz'))
    if tag=='A':
        for k in ('q','rank','pesi'):
            dst=temp/(k+'.npz')
            if not dst.exists():dst.symlink_to('../../tmpstock/'+k+'.npz')
        return
    dev=dict(np.load(T/f'dev_{tag}.npz'))
    rk=ref.copy()
    for k in 'DN':rk[k]=dev[k][:,-34:].copy()
    for k in 'dn':
        rk[k]=dev[k].copy();rk[k][:,:rk['ix'][0]]=0
    for k in ['ix','cut']:np.testing.assert_array_equal(dev[k][-34:],rk[k])
    for k in ['mask','tickers']:np.testing.assert_array_equal(dev[k],rk[k])
    if tag=='B':
        for k in ref:np.testing.assert_array_equal(ref[k],rk[k])
    np.savez_compressed(temp/'rank.npz',**rk)
    z,pairs=p.stock_market(np.load('tmpstock/prezzi.npz'),rk)
    z.q.update(dict(np.load(T/f'rischio_{tag}.npz')))
    z.q['dist']=np.load(T/f'dist_{tag}.npy')
    def din(z,feat):
        np.testing.assert_allclose(feat,np.load(T/f'din_audit_{tag}.npz')['features'][:,-34:],equal_nan=True)
        return np.load(T/f'din_{tag}.npy'),None
    p.din=din;p.weekly=lambda z,a,b:weekly(tag,dev,z,a,b)
    out,_,_=p.signals(z,pairs)
    assert (out['ids']!=1000).all() and (out['alert']<=1000).all()
    z.q['risk_mode'][:]=0
    assert not out['w'][:,:,:z.ix[0]].any()
    np.savez(temp/'q.npz',**{k:z.q[k] for k in 'O C L PC dates tickers gap observed low_observed risk_mode recovery cooldown_rule ud1 uneg g dist'.split()})
    np.savez_compressed(temp/'pesi.npz',**out,ix=z.ix,cut=z.cut,start=first,mesi=m,nomi=p.NOMI,dates=z.q['dates'])
    print(tag,'segnali O7',np.count_nonzero(out['alert'],axis=(0,2)))
if __name__=='__main__':make(sys.argv[1])
