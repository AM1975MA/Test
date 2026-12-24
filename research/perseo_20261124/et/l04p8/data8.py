import os
for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
import numpy as np,pandas as pd,sys,subprocess
from pathlib import Path
areas=['TR','USA','EU']
def check(*names):
    for k in names:subprocess.run(['sha256sum','-c','--quiet','p8/'+k+'.sha256'],check=True)
def save(x,f):pd.DataFrame(x).to_csv('p8/'+f+'.csv',index=False,float_format='%.10g')
def load(f):return dict(np.load(f))
def corr(ret,h):
    a=ret[-120:];b=ret[-120-h:len(ret)-h]
    v=np.isfinite(a).astype(float);w=np.isfinite(b).astype(float)
    A=np.nan_to_num(a);B=np.nan_to_num(b)
    n=v.T@w;N=n.clip(1);x=A.T@w;y=v.T@B
    va=(A*A).T@w-x*x/N;vb=v.T@(B*B)-y*y/N
    ok=(n>=80)&(va>1e-12)&(vb>1e-12);np.fill_diagonal(ok,False)
    C=np.where(ok,(A.T@B-x*y/N)/np.sqrt((va*vb).clip(1e-30)),0).clip(-1,1)
    if h==0:np.testing.assert_allclose(C,C.T,atol=1e-10)
    r,c=np.nonzero(ok[:4,:8])
    for i,j in zip(r[:3],c[:3]):
        z=np.isfinite(a[:,i]+b[:,j])
        np.testing.assert_allclose(C[i,j],np.corrcoef(a[z,i],b[z,j])[0,1],atol=1e-9)
    return C,ok
def encode(ret,ix,anchors):
    D=[]
    for days in [5,20,60,120]:
        r=ret[-days:];n=np.isfinite(r).sum(0);mu=np.nansum(r,0)/n.clip(1)
        vol=np.sqrt(np.nansum((r-mu)**2,0)/n.clip(1))
        D.extend([np.where(n>=days*.6,mu*np.sqrt(days)/vol.clip(.0001),0).clip(-6,6),np.where(n>=days*.6,np.log(vol.clip(.0001)),-5)])
    D=np.array(D).T
    G=[];R=[];Z=[];details=[];lookup={k:i for i,k in enumerate(ix)}
    for h in (0,1,5):
        C,ok=corr(ret,h);n=ok.sum(1);d=n.clip(1);A=np.abs(C);s=A.sum(1).clip(1e-9)
        mu=C.sum(1)/d;ab=s/d
        edges=[mu,ab,(C*C).sum(1)/d,C.max(1),C.min(1)]
        for t in [-.5,-.2,0,.2,.5]:edges.append(((C>t)&ok).sum(1)/d)
        # One graph propagation step on the entire universe, excluding diagonal.
        edges.extend([C@mu/s,A@ab/s])
        G.append(np.array(edges).T)
        X=np.zeros((len(ix),len(anchors)))
        for k,i in enumerate(anchors):
            if i in lookup:X[:,k]=C[:,lookup[i]]
        R.append(X)
        Z.append((C@D[:,::2])/s[:,None])
        details.extend([ok.sum(),sum(n==0)])
    return dict(G0=G[0],G=np.column_stack(G),R=np.column_stack(R),D=D,GD=np.column_stack(G+[D]+Z)),details
def main(m):
    q=load('privP/'+m+'_data.npz');c,v,o,cut,ids,ptr=[q[k] for k in ['c','v','o','cut','ids','ptr']]
    dt=pd.read_csv('s3/time'+m+'.csv');assert np.array_equal(dt['first'],cut)
    orig=load('priv2/'+m+'.npz');assert np.array_equal(orig['X'][:,1],ids[ptr[21]:])
    init=np.sort(ids[:ptr[1]]);anchors=init[np.linspace(0,len(init)-1,64).astype(int)]
    assert len(set(anchors))==64
    parts=[];out=[];trace=[]
    for j,d in enumerate(cut):
        ix=ids[ptr[j]:ptr[j+1]];assert len(set(ix))==len(ix)
        x=c[d-126:d,ix];vol=v[d-126:d,ix]
        with np.errstate(divide='ignore',invalid='ignore'):
            ret=np.diff(np.log(x),axis=0)
        ret[~((vol[1:]>0)&(vol[:-1]>0)&np.isfinite(ret))]=np.nan
        f,z=encode(ret,ix,anchors);parts.append(f)
        y=c[d+19,ix]/o[d,ix]-1;ok=(v[d:d+20,ix]>0).all(0)&np.isfinite(y)
        out.append(np.where(ok,y,np.nan))
        trace.append([m,dt.date[j],j,d,d-1,d+19,len(ix),sum(ok)]+z)
    Y=np.concatenate(out);np.testing.assert_allclose(Y[ptr[21]:],np.load('priv3/y'+m+'.npy'),atol=1e-12,rtol=0,equal_nan=True)
    F={k:np.vstack([v[k] for v in parts]).astype('f') for k in parts[0]}
    assert all(np.isfinite(v).all() for v in F.values())
    np.savez('priv8/'+m+'.npz',**F,cut=cut,ptr=ptr,ids=ids,dates=dt.date.to_numpy(str),j=np.repeat(np.arange(55),np.diff(ptr)),y=np.where(np.isfinite(Y),1+(Y>=.03).astype(int)-(Y<=-.03).astype(int),-1))
    save(pd.DataFrame(trace,columns='area date j cut last close n valid edges0 no0 edges1 no1 edges5 no5'.split()),'data_'+m)
    print(m,[x.shape for x in F.values()])
if __name__=='__main__':check('input');main(sys.argv[1])
