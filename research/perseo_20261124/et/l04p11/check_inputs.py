from build11 import *
from scipy.stats import rankdata
from score11 import daily,met,hard,hm
def smoke():
    y=np.array([1,1,1,0,1,0,1,0]);t=np.array([0,0,1,1,1,1,1,1])
    p=np.column_stack([y,1-y,np.ones(8)*.5])
    z=met(daily(t,y,p,y>=0).sum(0))
    np.testing.assert_allclose(z['AUC'],[1,0,.5])
    np.testing.assert_allclose(z['Brier'],[0,1,.25])
    hh=np.array([0,1,2,0,1,2]);u=np.array([0,1,2,2,0,1])
    a,_=hard(np.zeros(6),u,hh[:,None],u>=0);b=hm(a.sum(0))
    np.testing.assert_allclose([b['recall'][0],b['opposite'][0],b['missed'][0],b['precision'][0]],[.5,.25,.25,.5])
def run(m):
    q=load('priv9/'+m+'.npz');src=load('privP/'+m+'_data.npz');a=load('priv11/'+m+'.npz')
    x=np.load('priv9/'+m+'_X.npy',mmap_mode='r');ctx=np.load('priv11/'+m+'_ctx.npy',mmap_mode='r')
    c,v,o=src['c'],src['v'],src['o'];N=c.shape[1];rng=np.random.default_rng(42)
    assert np.all(a['links']!=np.arange(N)[None,:,None])
    test=0;z=a['returns'];epochs=a['epochs'];valid=np.isfinite(z[:,:,0]);err=0
    for j,d in enumerate(epochs):
        links=a['links'][j];ids=np.flatnonzero(q['activ'][d])
        if not len(ids):continue
        # Independently recompute Pearson for every candidate of three sampled ETFs at each refresh.
        xx=c[max(0,d-121):d];vv=v[max(0,d-121):d];ok=(vv>0)&(xx>0)&np.isfinite(xx)
        with np.errstate(divide='ignore',invalid='ignore'):
            r=np.where(ok[:-1]&ok[1:],np.diff(np.log(xx),axis=0).clip(-.35,.35),np.nan)[-120:]
        for i in rng.choice(ids,min(3,len(ids)),replace=False):
            pair=np.isfinite(r)&np.isfinite(r[:,i,None]);n=pair.sum(0)
            u=np.where(pair,r,0);w=np.where(pair,r[:,i,None],0)
            u=np.where(pair,u-u.sum(0)/n.clip(1),0);w=np.where(pair,w-w.sum(0)/n.clip(1),0)
            cor=(u*w).sum(0)/np.sqrt((u*u).sum(0).clip(1e-14)*(w*w).sum(0).clip(1e-14))
            ix=np.flatnonzero(q['activ'][d]&(n>=60)&(cor>=.30)&(cor<.98))
            near=ix[np.argsort(-cor[ix],kind='stable')[:8]];other=links[i][links[i]<N]
            # Exact ties may resolve in a different order with centred sums.
            np.testing.assert_allclose(cor[near],cor[other],rtol=0,atol=1e-8)
            test+=1
    for d in np.unique(np.r_[q['cut'],rng.integers(2,len(x),80)]):
        ok=q['activ'][d]&(v[d:d+20]>0).all(0)&(o[d]>0)&(c[d+19]>0)
        with np.errstate(divide='ignore',invalid='ignore'):f=c[d+19]/o[d]-1
        ok&=np.isfinite(f)
        np.testing.assert_array_equal(valid[d],ok&(ok.sum()>1))
        if ok.sum()<2:continue
        j=np.searchsorted(epochs,d,side='right')-1
        ids=np.flatnonzero(q['activ'][d]);rows=x[d][:,np.r_[0:5,50:58]].astype(float)
        for i in rng.choice(np.flatnonzero(ok),min(5,ok.sum()),replace=False):
            chosen=a['links'][j,i];chosen=chosen[chosen<N];peer=chosen[ok[chosen]]
            others=np.flatnonzero(ok);M=np.mean(f[others[others!=i]])
            G=np.mean(f[peer]) if len(peer)>=3 else M
            err=max(err,np.abs(z[d,i]-[M,G-M,f[i]-G]).max())
            assert (len(peer)>=3)==a['local'][d,i]
            hist=chosen[q['activ'][d,chosen]];mc=rows[ids[ids!=i]].mean(0)
            gc=rows[hist].mean(0) if len(hist)>=3 else mc
            np.testing.assert_allclose(ctx[d,i],np.r_[mc,gc-mc,len(hist)/8],rtol=.001,atol=.00001)
    assert err<1e-10
    print(m,'peer rows checked',test,'max target error',err,flush=True)
if __name__=='__main__':
    smoke()
    for m in areas:run(m)
