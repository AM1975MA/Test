"""Intervalli esplorativi per sottogruppi. Nulla viene usato per addestrare."""
import numpy as np,pandas as pd
conf=np.load('priv3/conf.npz')
def BA(c):
    with np.errstate(divide='ignore',invalid='ignore'):
        return 50*(c[...,0]/c[...,1]+c[...,2]/c[...,3])
rows=[];baskets=[]
for m in ['TR','EU','USA']:
    ref=np.load('priv2/'+m+'.npz');x=ref['X'];t=x[:,-1].astype(int)
    q=np.load('priv3/pred'+m+'.npz')['pq'][:,0,:,1]
    sel=q[:,[2,6]]>=q[:,0:1];y=np.load('priv3/y'+m+'.npy')
    fam=x[:,2].astype(int);key=t*(1+fam.max())+fam
    for g in ['cat','A2_dec','O_dec','O_10','F7']:
        c=conf[m+'_'+g][:,[2,6,7,8,32],:]
        tags=['S','SR','MSR','D','Rold']
        est=BA(c.sum(0))
        rng=np.random.default_rng(17206)
        for L in (3,6):
            starts=rng.integers(0,34,size=(5000,(34+L-1)//L))
            idx=((starts[:,:,None]+np.arange(L))%34).reshape(5000,-1)[:,:34]
            vals=BA(c[idx].sum(1))
            for j,label in enumerate(tags):
                lo,hi=np.nanpercentile(vals[:,j],[2.5,97.5])
                a,b=np.nanpercentile(vals[:,j]-vals[:,-1],[2.5,97.5])
                rows.append(dict(m=m,g=g,model=label,L=L,BA=est[j],low=lo,high=hi,delta=est[j]-est[-1],
                 low_delta=a,high_delta=b,invalid=np.isnan(vals[:,j]).sum()))
        flags=ref['bits']&(1<<list(ref['groups']).index(g))>0
        out=[]
        for flag in flags:
            ix=flag&np.isfinite(y)&(np.abs(y)>=.03);pos=y[ix]>0
            w=1/np.bincount(key[ix])[key[ix]]
            w/=np.bincount(t[ix],w)[t[ix]]
            call=np.column_stack([sel[ix],x[ix,4]>=0])
            aa=BA(np.array([[w@(pos&h),w@pos,w@(~pos&~h),w@~pos] for h in call.T]))
            out.append(aa)
        np.testing.assert_allclose(out[-1],est[[0,1,-1]],atol=1e-8)
        out=np.array(out[:-1])
        for j,label in enumerate(tags[:2]):
            d=out[:,j]-out[:,-1]
            baskets.append(dict(m=m,g=g,model=label,median=np.nanmedian(out[:,j]),delta_median=np.nanmedian(d),
               win=(d>1e-10).sum(),loss=(d< -1e-10).sum(),n=np.isfinite(d).sum()))
pd.DataFrame(rows).to_csv('s3/secondary.csv',index=False,float_format='%.9g')
pd.DataFrame(baskets).to_csv('s3/secondary_baskets.csv',index=False,float_format='%.9g')
