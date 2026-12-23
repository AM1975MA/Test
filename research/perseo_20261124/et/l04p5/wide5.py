"""Prediction only. Run at archive root. The current label is never read."""
import os
for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):os.environ[k]='1'
import numpy as np,pandas as pd,subprocess
from scipy.special import expit
from pathlib import Path
out=Path('privWide');out.mkdir(exist_ok=True)
models='F B E V D G'.split()
labels='S StopV3 P PR Geo RiskPR Basic Freq Eigen Rotate Sync Breadth Both Opposite GeoP GeoPR GeoRisk'.split()
def returns(c,v):
    x=np.diff(np.log(c),axis=0)
    return np.where(v[1:]>0,x,np.nan)
def unit(x):
    v=np.isfinite(x);mu=np.nansum(x,0)/v.sum(0).clip(1)
    z=np.where(v,x-mu,0);d=np.linalg.norm(z,axis=0)
    return z/np.where(d>1e-12,d,1),d
def rho(h):
    n=h.shape[1];assert n>=4
    return ((h.sum(1)**2).sum()-(h*h).sum())/(n*(n-1))
def spectral(x):
    h,norm=unit(x);n=h.shape[1]
    assert (norm>1e-12).all()
    e,u=np.linalg.eigh(h@h.T)
    e=e[::-1].clip(0);assert e[2]>1e-10
    v=h.T@u[:,::-1][:,:3]/np.sqrt(e[:3])
    w=e/n
    rk=np.exp(-np.dot(w,np.log(w.clip(1e-16))))
    q=x[np.isfinite(x).any(1)];sync=abs(np.nanmean(np.sign(q),axis=1)).mean()
    disp=np.nanstd(q,axis=1).mean()
    return rho(h),np.array([w[0],w[:3].sum(),rk]),v,np.array([sync,disp])
def feature(c,v,ix):
    x=returns(c[:,ix],v[:,ix])
    assert len(x)==140
    a=x.reshape(7,20,-1)
    take=(np.isfinite(a[:5]).sum(1)>=18).all(0)&(np.isfinite(a[5:]).sum(1)>=18).all(0)
    for i in [5,6]:take&=unit(a[i])[1]>1e-12
    a=a[:,:,take];use=ix[take]
    hist=[]
    for z in a[:6]:
        h,n=unit(z);hist.append(rho(h[:,n>1e-12]))
    threshold=np.median(hist)
    r0,e0,v0,d0=spectral(a[5]);r1,e1,v1,d1=spectral(a[6])
    rot=v0.T@v1
    R=np.array([np.sqrt(max(0,1-rot[0,0]**2)),np.sqrt(max(0,1-(rot*rot).sum()/3))])
    br=(np.nansum(a[6],axis=0)>0).mean()
    raw=np.r_[r0,r1,threshold,br,e1,e1-e0,R,d1,d1-d0]
    return use,raw
def future(c,v,d,use):
    # Caller passes only the prefix available at the new origin.
    assert d+19<len(c)
    z=returns(c[d-1:d+20,use],v[d-1:d+20,use])
    h,n=unit(z);ok=(np.isfinite(z).sum(0)>=18)&(n>1e-12)
    return rho(h[:,ok]),(np.nansum(z[:,ok],0)>0).mean(),int(ok.sum()),ok
def regression(train,y,test):
    mu=train.mean(0);sd=train.std(0);sd[sd<1e-9]=1
    X=np.column_stack([np.ones(len(y)),((train-mu)/sd).clip(-3,3)])
    z=np.r_[1,((test-mu)/sd).clip(-3,3)]
    b=np.zeros(X.shape[1]);pen=np.r_[0,np.full(len(b)-1,.2)]
    for _ in range(50):
        p=expit(X@b);g=X.T@(p-y)/len(y)+pen*b
        if abs(g).max()<1e-11:break
        b-=np.linalg.solve((X.T*(p*(1-p)))@X/len(y)+np.diag(pen),g)
    assert abs(g).max()<1e-9
    return expit(z@b),b
def design(raw,target):
    # r0 r1 threshold breadth l1 l123 rank dl1 dl123 drank rot1 rot3 sync disp dsync ddisp
    dist=raw[:,1]-raw[:,2] if target==0 else raw[:,3]-.5
    B=np.c_[abs(dist),raw[:,1:4:2]]
    if target==0:B=np.c_[dist,B]
    # for breadth the signed distance equals breadth minus a constant
    return [B,np.c_[B,raw[:,4:10]],np.c_[B,raw[:,10:12]],np.c_[B,raw[:,12:]],np.c_[B,raw[:,4:]]]
def run(m):
    q=dict(np.load('privP/'+m+'_data.npz'))
    c,v,cut,ids,ptr=[q[k] for k in ['c','v','cut','ids','ptr']]
    ref=np.load('priv4/'+m+'.npz');S=ref['calls'][:,0]
    r=np.load('priv2/'+m+'.npz');dates=pd.read_csv('s3/time'+m+'.csv')
    assert np.array_equal(cut,dates['first']) and np.array_equal(r['dates'],dates.date[21:])
    assert np.array_equal(ids[ptr[21]:],r['X'][:,1]) and np.array_equal(ref['keys'],r['X'][:,[1,-1]])
    assert np.array_equal(ref['day'],np.repeat(cut[21:],np.diff(ptr)[21:]))
    prev=np.load('privP4/'+m+'.npz');assert np.array_equal(S,prev['calls'][:,0])
    raw=[];members=[];resolved=[];cursor=0
    prob=np.zeros((34,2,6))
    for j,d in enumerate(cut):
        ix=ids[ptr[j]:ptr[j+1]]
        use,row=feature(c[d-141:d],v[d-141:d],ix)
        raw.append(row);members.append(use)
        feat.append([m,dates.date[j],j,d,d-1,len(ix),len(use),*row])
        if j<21:continue
        while cursor<j and cut[cursor]+19<d:
            rr,bb,n,_=future(c[:d],v[:d],cut[cursor],members[cursor])
            old=raw[cursor]
            resolved.append([(rr>=old[2])!=(old[1]>=old[2]),(bb>=.5)!=(old[3]>=.5)])
            cursor+=1
        assert cursor>0 and cut[cursor-1]+19<d
        for b in (0,1):
            y=np.array(resolved,dtype=float)[:,b];enough=(len(y)>=12 and min(y.sum(),len(y)-y.sum())>=2)
            pi=prob[j-21,b];pi[:]=(y.sum()+1)/(len(y)+2)
            if enough:
                for h,X in enumerate(design(np.array(raw),b),1):
                    pi[h],beta=regression(X[:cursor],y,X[-1]);coefs.append([m,dates.date[j],b,models[h],*beta])
            assert np.all((0<pi)&(pi<1))
            predictions.append([m,dates.date[j],j,b,d,d-1,cut[cursor-1]+19,len(y),int(y.sum()),int(enough),*pi])
    rows=np.repeat(prob,np.diff(ptr)[21:],axis=0)
    F,B,E,V,D,G=(rows[:,0,:]<.5).T;direct=rows[:,1,5]<.5
    z=prev['calls'];assert list(prev['labels'][[0,1,2,4,11]])==['S','StopV3','P','PR','RiskPR']
    def apply(t,h=1):return np.where(t,z[:,h],S)
    C=np.column_stack([S,z[:,1],z[:,2],z[:,4],apply(G),z[:,11],apply(B),apply(F),apply(E),apply(V),apply(D),apply(direct),apply(G&direct),apply(~G),apply(G,2),apply(G,4),apply(G,11)])
    assert (abs(C)==1).all() and len(labels)==C.shape[1]
    np.savez_compressed(out/(m+'.npz'),calls=C,labels=labels,models=models,regular=prev['regular'],s=prev['s'],prob=prob,raw=raw,members=np.concatenate(members),ptr=np.cumsum([0]+list(map(len,members))))
if __name__=='__main__':
    subprocess.run('sha256sum --quiet -c p5/input.sha256'.split(),check=True)
    feat=[];coefs=[];predictions=[]
    for m in ['TR','USA','EU']:run(m)
    for k,data,cols in [('features',feat,'m date j cut last panel n rho0 rho threshold breadth l1 l123 rank dl1 dl123 drank rot1 rot3 sync dispersion dsync ddisp'.split()),('predictions',predictions,'m date j target cut last train_end n_train changes trained'.split()+models)]:
        pd.DataFrame(data,columns=cols).to_csv('wide/'+k+'.csv',index=False,float_format='%.12g')
    for m in ['TR','USA','EU']:
        pd.DataFrame([x for x in coefs if x[0]==m],columns=['m','date','target','model']+['b'+str(k) for k in range(17)]).to_csv('wide/coef_'+m+'.csv',index=False,float_format='%.12g')

