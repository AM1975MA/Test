"""Separate implementation of membership, regression, labels and pair scoring."""
import os
for key in ['OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS']:os.environ[key]='1'
import numpy as np,pandas as pd
from scipy.optimize import minimize
from scipy.special import expit
def estimate(A,b,t):
    if len(b)<12 or min(b.sum(),len(b)-b.sum())<2:return (b.sum()+1)/(len(b)+2)
    mu=A.mean(0);sd=A.std(0);sd[sd<1e-9]=1.
    D=np.column_stack([np.ones(len(A)),np.clip((A-mu)/sd,-3,3)])
    z=np.r_[1,np.clip((t-mu)/sd,-3,3)]
    def f(theta):
        h=D@theta
        return (np.mean(np.logaddexp(0,h)-h*b)+.1*(theta[1:]@theta[1:]),D.T@(expit(h)-b)/len(b)+np.r_[0,.2*theta[1:]])
    est=minimize(f,np.zeros(len(z)),method='BFGS',jac=True,options={'gtol':1e-10})
    assert np.abs(est.jac).max()<2e-7
    return expit(z@est.x)
summary=pd.read_csv('p6/summary.csv')
for m in ['TR','USA','EU']:
    q=dict(np.load('privP/'+m+'_data.npz'));a=dict(np.load('priv6/'+m+'.npz'))
    r=dict(np.load('priv2/'+m+'.npz'));anc=np.load('priv3/axes'+m+'.npy')
    C=q['c'];V=q['v'];U=[];G=[];rows=[];X=[];errs=[];Y=[];N=0;flips=0
    for j,d in enumerate(q['cut']):
        ix=q['ids'][slice(*q['ptr'][j:j+2])]
        p=np.log(C[d-141:d]);ret=p[1:]-p[:-1];ret[~(V[d-140:d]>0)]=np.nan
        ok=np.isfinite(ret[:100]).reshape(5,20,-1).sum(1).min(0)>=18
        ok&=np.isfinite(ret[100:]).all(0)&(np.ptp(ret[-40:-20],axis=0)>0)&(np.ptp(ret[-20:],axis=0)>0)
        use=ix[ok[ix]];sl=slice(*a['ptr'][j:j+2]);np.testing.assert_array_equal(use,a['ids'][sl])
        R=ret[:120,use];valid=np.isfinite(R);R=np.nan_to_num(R);cor=[]
        for k in anc:
            u=ret[:120,k,None];mask=valid&np.isfinite(u);w=np.where(mask,u,0);x=np.where(mask,R,0);n=mask.sum(0)
            num=n*(w*x).sum(0)-x.sum(0)*w.sum(0)
            den=np.sqrt((n*(x*x).sum(0)-x.sum(0)**2)*(n*(w*w).sum(0)-w.sum(0)**2))
            cor.append(np.where((n>=80)&(den>0),num/den.clip(1e-16),-np.inf))
        group=np.argmax(cor,0);np.testing.assert_array_equal(group,a['group'][sl])
        U.append(use);G.append(group)
        signs=np.column_stack([(ret[t:b,use].sum(0)>0) for t,b in [(120,140),(130,135),(135,140)]])
        now,first,second=signs.mean(0)
        mat=ret[120:,use];unit=(mat-mat.mean(0))/mat.std(0)
        n=len(group);rho=(np.mean(unit.sum(1)**2)-n)/(n*(n-1))
        gaps=[];row=[]
        for i in range(9):
            inside=group==i
            if inside.sum()>=3 and (~inside).sum()>=10:
                z=signs[~inside].mean(0);w=signs[inside].mean(0)
                v=(w[1:]-z[1:])*(-1 if z[0]>=.5 else 1);row.append(np.r_[z[0],abs(z[0]-.5),z[1:],v]);gaps.extend(v)
            else:row.append(np.full(6,np.nan));gaps.extend([0.,0.])
        rows.append(row);X.append(np.r_[abs(now-.5),rho,now,first,second,gaps])
        np.testing.assert_allclose(X[-1],np.r_[a['base'][j],a['gap'][j].flatten()],atol=2e-12)
        N+=n
        if j<21:continue
        while len(Y)<j and q['cut'][len(Y)]+20<=d:
            k=len(Y);t=q['cut'][k];ii=U[k]
            rw=np.diff(np.log(C[t-1:t+20,ii]),axis=0);rw[~(V[t:t+20,ii]>0)]=np.nan
            ok=(np.isfinite(rw).sum(0)>=18)&(np.nanmax(rw,0)>np.nanmin(rw,0))
            rise=np.nansum(rw,axis=0)>0
            values=[int((rise[ok].mean()>=.5)!=(X[k][2]>=.5))]
            for i,z in enumerate(rows[k]):
                eligible=ok&(G[k]!=i)
                values.append(int((rise[eligible].mean()>=.5)!=(z[0]>=.5)) if np.isfinite(z[0]) and eligible.any() else np.nan)
            Y.append(values)
        A=np.array(X);b=np.array(Y);w=len(Y)
        for k,col in [(3,1),(5,2),(23,3)]:
            p=estimate(A[:w,:k],b[:,0],A[j,:k]);target=a['prob'][j-21,col]
            errs.append(abs(p-target));flips+=int((p<.5)!=(target<.5))
        for i in range(9):
            if not np.isfinite(row[i][0]):continue
            u=np.array(rows)[:,i];incl=np.flatnonzero(np.isfinite(b[:,i+1]))
            for col,k in enumerate([4,6]):
                p=estimate(u[incl,:k],b[incl,i+1],u[j,:k]);errs.append(abs(p-a['external'][j-21,i,col]))
    assert max(errs)<1e-6 and flips==0
    hist={};f=0;z=0;lost=0;new=0
    calls=np.load('privP4/'+m+'.npz')['calls']
    for k,item in enumerate(r['X']):
        i,j=int(item[1]),int(item[-1]);d=q['cut'][j+21]
        if not (r['bits'][-1,k]&(1<<list(r['groups']).index('A2_dec'))):continue
        if not (V[d:d+20,i]>0).all():continue
        y=C[d+19,i]/q['o'][d,i]-1
        if not abs(y)>=.03:continue
        s,stop=calls[k,:2];h=stop if a['prob'][j,3]<.5 else s;assert h==a['calls'][k,4]
        if (i,j-1) in hist:
            last,b,t=hist[i,j-1]
            if last==np.sign(y):f+=int(t!=h)
            else:
                orig=b==last and s==np.sign(y);hit=t==last and h==np.sign(y)
                z+=int(hit);lost+=int(orig and not hit);new+=int(hit and not orig)
        hist[i,j]=(np.sign(y),s,h)
    ref=summary.query("m==@m and g=='A2_dec' and method=='Prop'").iloc[0]
    assert [f,z,lost,new]==[ref['false'],ref.exact,ref.lost,ref.gained]
    print(m,'55 calendari,',N,'assegnazioni,',len(errs),'stime, scarto massimo %.3g'%max(errs),', decisioni discordanti',flips,', falsi / esatte / perse / nuove',f,z,lost,new)
print('AUDIT_OK')
