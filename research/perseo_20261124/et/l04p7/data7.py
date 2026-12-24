import os
for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
import numpy as np,pandas as pd,subprocess
from pathlib import Path
from scipy.special import expit
areas=['TR','USA','EU']
def check(*names):
    for n in names:subprocess.run(['sha256sum','--quiet','-c','p7/'+n+'.sha256'],check=True)
def save(d,f):
    pd.DataFrame(d).to_csv(f+'.csv',index=False,float_format='%.11g')
def outcome(c,o,v,i,ix):
    assert i+19<len(c)
    z=c[i+19,ix]/o[i,ix]-1
    return np.where((v[i:i+20,ix]>0).all(0)&np.isfinite(z),z,np.nan)
def avg(x,ax=0):return np.nansum(x,axis=ax)/np.isfinite(x).sum(axis=ax).clip(1)
def block(c,v,ix,anc):
    assert len(c)==141
    X=np.diff(np.log(c),axis=0);X[~(v[1:]>0)]=np.nan
    x=X[:,ix];a=X[:,anc];h=x[:120]
    sigma=np.sqrt(avg((h-avg(h))**2)).clip(.0001)
    correlations=[];betas=[];scales=[]
    for k,i in enumerate(anc):
        z=a[:120,k,None];ok=np.isfinite(h+z)
        b=np.where(ok,h,np.nan);f=np.where(ok,z,np.nan)
        b=np.nan_to_num(b-avg(b));f=np.nan_to_num(f-avg(f))
        u=(b*f).sum(0);w=(f*f).sum(0);t=(b*b).sum(0)
        correlations.append(np.where((ok.sum(0)>=80)&(ix!=i)&(w>1e-12)&(t>1e-12),u/np.sqrt((w*t).clip(1e-25)),-np.inf))
        betas.append(u/w.clip(1e-18));scales.append(np.sqrt(w/ok.sum(0).clip(1)).clip(.0001))
    R=np.array(correlations);grp=R.argmax(0);at=(grp,np.arange(len(ix)));rho=R[at]
    known=np.isfinite(rho);grp[~known]=-1
    beta=np.where(known,np.array(betas)[at],0);scale=np.where(known,np.array(scales)[at],1)
    sec=np.where(known,a[-20:,grp],np.nan)
    w=x[-20:].reshape(4,5,-1);q=sec.reshape(4,5,-1)
    vol=np.sqrt(avg((w-avg(w,1)[:,None,:])**2,1))
    valid=np.isfinite(w);sz=valid.sum(1);cnt=sz.clip(1)
    own=np.nansum(w,1)/np.sqrt(cnt)/sigma
    sector=np.nansum(q,1)/np.sqrt(np.isfinite(q).sum(1).clip(1))/scale
    resid=np.nansum(w-beta*q,1)/np.sqrt(cnt)/sigma
    rise=(np.nansum(w,1)>0).astype(float);ok=sz>=4
    net=np.where(ok,2*rise-1,0)
    # Breadth and group gap exclude the ETF itself
    allN=ok.sum(1,keepdims=True)-ok;allZ=net.sum(1,keepdims=True)-net
    br=allZ/allN.clip(1);gap=np.zeros_like(br)
    for k in range(9):
        member=grp==k
        n=ok[:,member].sum(1,keepdims=True)-ok[:,member]
        z=net[:,member].sum(1,keepdims=True)-net[:,member]
        b=allN[:,member]-n
        gap[:,member]=np.where((n>=2)&(b>=10),z/n.clip(1)-(allZ[:,member]-z)/b.clip(1),0)
    agreement=avg(np.sign(w*q),1)
    chans=np.stack([own,sector,resid,br,gap,vol/sigma,agreement,sz/5],-1).transpose(1,0,2)
    return chans,np.where(known,rho,0),sigma,grp
def make(m):
    q=dict(np.load('privP/'+m+'_data.npz'))
    c,v,o,cut,ids,ptr=[q[k] for k in ['c','v','o','cut','ids','ptr']]
    anc=np.load('priv3/axes'+m+'.npy');r=dict(np.load('priv2/'+m+'.npz'))
    t=pd.read_csv('s3/time'+m+'.csv');assert np.array_equal(cut,t['first']) and np.array_equal(t.date[21:],r['dates'])
    assert np.array_equal(ids[ptr[21]:],r['X'][:,1])
    features=[];meta=[];trace=[]
    for j,d in enumerate(cut):
        ix=ids[ptr[j]:ptr[j+1]];prior=np.full(len(ix),np.nan)
        if j and cut[j-1]+19<d:
            prev=ids[ptr[j-1]:ptr[j]];use=np.isin(ix,prev)
            prior[use]=outcome(c[:d],o[:d],v[:d],cut[j-1],ix[use])
        take=abs(prior)>=.03
        trace.append(dict(m=m,date=t.date[j],j=j,d=d,last=d-1,prior_end=cut[j-1]+19 if j else -1,universe=len(ix),eligible=take.sum()))
        if not take.any():continue
        z,rho,sd,g=block(c[d-141:d],v[d-141:d],ix,anc)
        z=z[take];s=np.sign(prior[take]);z[:,:,:5]*=-s[:,None,None]
        features.append(np.c_[z.reshape(len(s),32),s,np.abs(prior[take]),rho[take],np.log(sd[take])])
        meta.append(np.c_[np.full(len(s),j),ix[take],np.flatnonzero(take)+ptr[j]-ptr[21],s,g[take]])
    X=np.vstack(features);j,i,row,s,grp=np.vstack(meta).astype(int).T
    assert np.isfinite(X).all()
    np.savez_compressed('priv7/data_'+m+'.npz',X=X,j=j,i=i,row=row,s=s,grp=grp,cut=cut,dates=t.date.to_numpy(str))
    save(trace,'p7/time_'+m)
    print(m,len(X),sum(j>=21),len(np.unique(j[j>=21])),sum(grp<0))
class Walk:
    def __init__(self,m):
        self.m=m
        self.__dict__.update(dict(np.load('priv7/data_'+m+'.npz')))
        self.q=dict(np.load('privP/'+m+'_data.npz'))
        self.y=np.full(len(self.j),np.nan);self.cursor=0
    def advance(self,j):
        d=self.cut[j];q=self.q
        while self.cursor<j and self.cut[self.cursor]+19<d:
            k=self.cursor;a=self.j==k
            r=outcome(q['c'][:d],q['o'][:d],q['v'][:d],self.cut[k],self.i[a])
            self.y[a]=np.where(abs(r)>=.03,r*self.s[a]<0,np.nan);self.cursor+=1
        assert np.all(self.cut[self.j[np.isfinite(self.y)]]+19<d)
        tr=np.flatnonzero(np.isfinite(self.y));te=np.flatnonzero(self.j==j)
        tt=self.j[tr];w=1/np.bincount(tt)[tt];w=w/w.sum()
        x=self.X[tr];mu=w@x;sd=np.sqrt(w@((x-mu)**2));sd[sd<1e-8]=1
        std=lambda z:((z-mu)/sd).clip(-4,4)
        return tr,te,std(x),std(self.X[te]),self.y[tr],w
if __name__=='__main__':
    check('input')
    Path('priv7').mkdir(exist_ok=True)
    for m in areas:make(m)
