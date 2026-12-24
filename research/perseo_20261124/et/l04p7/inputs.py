"""L04P7. Matrices for one opening at a time. No future target files."""
import os
for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
import numpy as np,pandas as pd,sys,subprocess
from pathlib import Path
areas=['TR','USA','EU']
def save(rows,name):pd.DataFrame(rows).to_csv('p7/'+name+'.csv',index=False,float_format='%.12g')
def div(x,n):return np.divide(x,n,out=np.zeros(np.broadcast(x,n).shape),where=n>1e-12)
def build(c,v,ids,anc,prior):
    # 141 closes inclusive of d-1. Retain the P5/P6 volume convention.
    assert len(c)==141
    r=np.where(v[1:]>0,np.diff(np.log(c),axis=0),np.nan)
    x=r[:,ids];h=x[:120];n=len(ids);g=np.full(n,-1);rho=np.full(n,-np.inf)
    beta=np.zeros(n);alpha=np.zeros(n);sig=np.zeros(n)
    vol=np.sqrt(div(np.nansum((h-div(np.nansum(h,0),np.isfinite(h).sum(0)))**2,0),np.isfinite(h).sum(0)))
    vol[np.isfinite(h).sum(0)<80]=0
    for i,idx in enumerate(anc):
        z=r[:120,idx,None];mask=np.isfinite(h+z);k=mask.sum(0)
        a=div(np.where(mask,z,0).sum(0),k);b=div(np.where(mask,h,0).sum(0),k)
        A=np.where(mask,z-a,0);B=np.where(mask,h-b,0)
        aa=(A*A).sum(0);bb=(B*B).sum(0);ab=(A*B).sum(0)
        corr=div(ab,np.sqrt(aa*bb))
        take=(idx!=ids)&(k>=80)&(aa>1e-12)&(bb>1e-12)&(corr>rho)
        g[take]=i;rho[take]=corr[take];beta[take]=div(ab,aa)[take];alpha[take]=(b-beta*a)[take];sig[take]=np.sqrt(div(aa,k))[take]
    good=g>=0;rho[~good]=0
    assert (ids[good]!=anc[g[good]]).all()
    z=r[:,anc[g]];z[:,~good]=np.nan
    o=-np.sign(prior);blocks=[]
    for j in range(120,140,5):
        u=x[j:j+5];w=z[j:j+5];ok=np.isfinite(u);both=ok&np.isfinite(w)
        count=ok.sum(0);s=np.nansum(u,0);delta=np.nansum(w,0)
        valid=(count==5);up=(s>0)&valid
        market=up.sum()/valid.sum()-.5 if valid.any() else 0
        gap=np.zeros(n)
        for i in range(9):
            inside=(g==i)&valid;outside=(g!=i)&valid&(g>=0)
            k=inside.sum()-inside.astype(int)
            if outside.any():
                gap=np.where((g==i)&(k>0),div(up[inside].sum()-(up&inside).astype(int),k)-up[outside].mean(),gap)
        eps=np.where(both,u-alpha-beta*w,0).sum(0)
        sd=np.sqrt(div(np.nansum((u-div(s,count))**2,0),count))
        agree=div(np.where(both,np.sign(w)*np.sign(u),0).sum(0),both.sum(0))
        blocks.append(np.c_[o*div(s,vol*np.sqrt(count)),o*div(delta,sig*np.sqrt(np.isfinite(w).sum(0))),o*div(eps,vol*np.sqrt(both.sum(0))),o*market,o*gap,sd,agree,count/5])
    return np.column_stack(blocks+[np.c_[-o,abs(prior),rho,vol]]),g
def realized(q,j):
    d=q['cut'][j];ids=q['ids'][q['ptr'][j]:q['ptr'][j+1]]
    y=q['c'][d+19,ids]/q['o'][d,ids]-1
    y[~(q['v'][d:d+20,ids]>0).all(0)]=np.nan
    return y
def prepare(m):
    q=dict(np.load('privP/'+m+'_data.npz'));anc=np.load('priv3/axes'+m+'.npy')
    cut,ptr,ids=[q[k] for k in ('cut','ptr','ids')];dates=pd.read_csv('s3/time'+m+'.csv');assert np.array_equal(cut,dates['first'])
    N=len(ids);X=np.zeros((N,36));prior=np.zeros(N);month=np.repeat(np.arange(55),np.diff(ptr))
    close=np.full(N,np.nan);trace=[];k=0
    for j,d in enumerate(cut):
        sl=slice(ptr[j],ptr[j+1]);ix=ids[sl];assert len(np.unique(ix))==len(ix)
        while k<j and cut[k]+19<d:
            close[ptr[k]:ptr[k+1]]=realized(q,k);k+=1
        assert k==sum(cut+19<d)
        if k==j and j:
            old=np.zeros(q['c'].shape[1]);old[ids[ptr[j-1]:ptr[j]]]=close[ptr[j-1]:ptr[j]]
            prior[sl]=np.where(abs(old[ix])>=.03,old[ix],0)
        X[sl],g=build(q['c'][d-141:d],q['v'][d-141:d],ix,anc,prior[sl])
        trace.append(dict(m=m,j=j,date=dates.date[j],d=d,last_feature=d-1,latest_outcome=cut[k-1]+19 if k else -1,closed=k,size=len(ix),eligible=sum(prior[sl]!=0),missing_anchor=sum((prior[sl]!=0)&(g<0))))
    assert np.isfinite(X).all()
    np.savez_compressed('priv7/'+m+'X.npz',X=X,month=month,prior=prior,cut=cut,dates=dates.date.to_numpy(str),ids=ids,ptr=ptr)
    return trace
def stages(m):
    data=dict(np.load('priv7/'+m+'X.npz'));q=dict(np.load('privP/'+m+'_data.npz'))
    X,t,p,cut,dates,ptr=[data[k] for k in ('X','month','prior','cut','dates','ptr')]
    y=np.full(len(p),np.nan);k=0
    for j in range(10,55):
        while k<j and cut[k]+19<cut[j]:
            sl=slice(ptr[k],ptr[k+1]);r=realized(q,k)
            y[sl]=np.where((p[sl]!=0)&(abs(r)>=.03),(r*p[sl]<0).astype(float),np.nan);k+=1
        tr=np.where(np.isfinite(y))[0];te=np.where((t==j)&(p!=0))[0]
        assert (cut[t[tr]]+19<cut[j]).all() and np.isnan(y[t>=j]).all()
        w=1/np.bincount(t[tr])[t[tr]];n=round(w.sum());base=(1+w@y[tr])/(2+n);w/=n
        z=X[tr];mu=w@z;sd=np.sqrt(w@(z-mu)**2);sd[sd<1e-7]=1
        norm=lambda a:np.clip((X[a]-mu)/sd,-6,6)
        yield j,dates[j],tr,te,norm(tr),norm(te),y[tr],w,base,t[tr],cut[k-1]+19
if __name__=='__main__':
    Path('priv7').mkdir(exist_ok=True)
    for f in ['input','locked','direct']:subprocess.run(['sha256sum','--quiet','-c','p6/'+f+'.sha256'],check=True)
    save(sum([prepare(m) for m in areas],[]),'timing')
