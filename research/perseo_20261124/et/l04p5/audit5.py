"""Seconda implementazione del protocollo primario su tutte le date."""
import os
for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):os.environ[k]='1'
import numpy as np,pandas as pd
from scipy.linalg import svd
from scipy.special import expit
from scipy.optimize import minimize
def corr(z):
    mu=np.nanmean(z,axis=0)
    a=np.nan_to_num(z-mu)
    ok=np.linalg.norm(a,axis=0)>1e-12
    a=a[:,ok]/np.linalg.norm(a[:,ok],axis=0)
    n=a.shape[1];r=(a.sum(1)@a.sum(1)-n)/(n*(n-1))
    return r,a
def sv(z):
    r,A=corr(z)
    _,w,v=svd(A,full_matrices=False)
    p=w**2/(w@w)
    return r,np.array([p[0],sum(p[:3]),np.exp(-np.sum(p*np.log(p.clip(1e-18))))]),v[:3],np.array([np.mean(np.abs(np.sum(np.sign(z),1))/z.shape[1]),np.sqrt(np.var(z,1)).mean()])
def pred(x,y,z):
    sd=x.std(0);sd[sd<1e-9]=1
    A=np.insert(np.clip((x-x.mean(0))/sd,-3,3),0,1,axis=1)
    Q=np.r_[1,np.clip((z-x.mean(0))/sd,-3,3)]
    def f(b):
        v=A@b
        return np.mean(np.logaddexp(v,0)-y*v)+.1*(b[1:]@b[1:]), A.T@(expit(v)-y)/len(y)+.2*np.r_[0,b[1:]]
    res=minimize(f,np.zeros(A.shape[1]),jac=True,method='BFGS',options={'gtol':1e-10})
    assert np.abs(res.jac).max()<2e-7
    return expit(Q@res.x)
stats=[]
for m in ['TR','USA','EU']:
    q=dict(np.load('privP/'+m+'_data.npz'));P=dict(np.load('privP5/'+m+'.npz'));ref=dict(np.load('privP4/'+m+'.npz'))
    cut=q['cut'];ptr=q['ptr'];c=q['c'];v=q['v'];rec=[];labels=[];worst=0;distance=0
    trace=pd.read_csv('p5/outcomes.csv').query('m==@m').reset_index(drop=True)
    for j,d in enumerate(cut):
        ix=q['ids'][ptr[j]:ptr[j+1]]
        # Only the pre-cut prefix contributes to the features
        u=c[d-141:d,ix]
        r=np.log(u[1:]/u[:-1]);r[v[d-140:d,ix]<=0]=np.nan
        r[~(v[d-140:d,ix]>0)]=np.nan
        ok=np.all(np.isfinite(r[-40:]),axis=0)
        older=np.logical_and.reduce([np.isfinite(r[k:k+20]).sum(0)>=18 for k in range(0,100,20)])
        use=older&ok&(np.nanstd(r[-40:-20],axis=0)>1e-12)&(np.nanstd(r[-20:],axis=0)>1e-12)
        names=ix[use];assert np.array_equal(names,P['members'][P['ptr'][j]:P['ptr'][j+1]])
        r=r[:,use]
        a,e0,h0,x0=sv(r[-40:-20]);b,e1,h1,x1=sv(r[-20:])
        med=np.median([corr(r[k:k+20])[0] for k in range(0,120,20)])
        angle=[np.linalg.norm(h0[:k]-(h0[:k]@h1[:k].T)@h1[:k])/np.sqrt(k) for k in [1,3]]
        up=(np.log(c[d-1,names]/c[d-21,names])>0).mean()
        # If endpoints coincide, the frozen path uses consecutive log differences.
        up0=(np.diff(np.log(c[d-21:d,names]),axis=0).sum(0)>0).mean()
        xx=np.r_[a,b,med,up0,e1,e1-e0,angle,x1,x1-x0];rec.append(xx)
        distance=max(distance,np.max(np.abs(P['raw'][j]-xx)))
        stats.append(dict(m=m,date=pd.read_csv('s3/time'+m+'.csv').date[j],j=j,panel=len(ix),older=sum(older),recent=sum(ok),both=sum(use),flat_tie_gap=abs(up-up0)))
        if j>=21:
            assert np.allclose([trace.rho[j-21],trace.threshold[j-21]],[b,med])
            allowed=cut[:j]+19<d
            for stage in range(2):
                y=np.array(labels)[allowed,stage].astype(float);z=np.array(rec)
                base=np.c_[z[:,1]-z[:,2],abs(z[:,1]-z[:,2]),z[:,1],z[:,3]] if not stage else np.c_[abs(z[:,3]-.5),z[:,1],z[:,3]]
                for i,add in enumerate([[],list(range(4,10)),[10,11],list(range(12,16)),list(range(4,16))]):
                    X=np.c_[base,z[:,add]]
                    val=pred(X[:-1][allowed],y,X[-1])
                    worst=max(worst,abs(val-P['prob'][j-21,stage,i+1]))
                    assert (val>=.5)==(P['prob'][j-21,stage,i+1]>=.5)
        # Reconstruct the scoring label, which cannot enter fitting before its exit
        f=np.diff(np.log(c[d-1:d+20,names]),axis=0);f[~(v[d:d+20,names]>0)]=np.nan
        valid=(np.isfinite(f).sum(0)>=18)&(np.nanstd(f,0)>1e-12)
        after=corr(f[:,valid])[0];after_b=(np.nansum(f[:,valid],axis=0)>0).mean()
        labels.append([(b>=med)!=(after>=med),(up0>=.5)!=(after_b>=.5)])
        if j>=21:assert np.array_equal(labels[-1],trace.loc[j-21,['changed','turn']].values.astype(bool))
    assert distance<1e-7 and worst<2e-6
    row=np.load('priv2/'+m+'.npz')['X'][:,-1].astype(int)
    for col,mask in [(4,P['prob'][:,0,5]<.5),(11,P['prob'][:,1,5]<.5),(13,P['prob'][:,0,5]>=.5)]:
        assert np.array_equal(P['calls'][:,col],np.where(mask[row],ref['calls'][:,1],ref['calls'][:,0]))
    print(m,'55 calendari, 68 bersagli, 340 stime. Massimo scarto geometria %.3g, probabilità %.3g'%(distance,worst))
pd.DataFrame(stats).to_csv('p5/support.csv',index=False,float_format='%.10g')
print('AUDIT_OK')
