"""Seconda implementazione del controllo DP. Usa sequenze congelate P2 e coefficienti arrotondati."""
import os
for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'): os.environ[k]='1'
import pandas as pd,numpy as np
from scipy.special import expit
coef=pd.read_csv("p3/coeff.csv").query('model=="DP"')
tr=pd.read_csv("p3/trace.csv");gr=pd.read_csv('p3/graphs.csv')
assert (tr['last']<tr.cut).all() and (tr.train_end<tr.cut).all() and (tr[tr.prev_end>=tr.cut].active==0).all()
def make(z,usable):
    ix=np.flatnonzero(usable)
    with np.errstate(invalid='ignore',divide='ignore'):
        corr=np.around(np.corrcoef(z[:,ix].T),10)
    r,c=np.where((corr>=.50)&(corr<.95));v=corr[r,c]
    order=np.lexsort((c,-v,r));r=r[order];c=c[order]
    counts=np.bincount(r,minlength=len(ix));take=np.arange(len(r))-np.repeat(counts.cumsum()-counts,counts)<10
    a=np.zeros((len(usable),len(usable)),bool);a[ix[r[take]],ix[c[take]]]=True
    strength=np.bincount(ix[r[take]],weights=v[order][take],minlength=len(usable))
    return a,strength
for m in ['TR','USA','EU']:
    q=dict(np.load('privP/'+m+'_data.npz'));f=dict(np.load('privP3/'+m+'.npz'))
    u=np.load('privP2/'+m+'.npz')['seq'];ptr=q['ptr'];prior={};past=[]
    worst=0.;grad=0.;n=0;edges=0
    table=gr[gr.m==m].reset_index(drop=True)
    for j,d in enumerate(q['cut']):
        sl=slice(ptr[j],ptr[j+1]);ix=q['ids'][sl];r=np.diff(np.log(q['c'][d-181:d,ix]),axis=0)
        valid=(np.isfinite(r[:120]).sum(0)>=100)
        dev=np.nanstd(r[:120,valid],axis=0);valid[valid]=dev>1e-8
        t=r[:120,valid];z=np.zeros_like(r);z[:,valid]=np.clip(np.nan_to_num((r[:,valid]-np.nanmean(t,0))/np.nanstd(t,0)),-6,6)
        s=np.array([prior.get(i,0) for i in ix]) if j and q['cut'][j-1]+19<d else np.zeros(len(ix))
        s[~valid|(np.isfinite(r[-40:]).sum(0)<36)]=0
        # Audit labels only. Maturity for use in gradients tested separately.
        y=q['c'][d+19,ix]/q['o'][d,ix]-1;ok=(abs(y)>=.03)&np.isfinite(y)&(q['v'][d:d+20,ix]>0).all(0)
        prior=dict(zip(ix[ok],np.sign(y[ok])))
        A=u[sl]*s[:,None,None]
        v3=(A[:,:4,1:].mean((1,2))<0)&(A[:,4:,1:].mean((1,2))>=0)
        X=[np.ones(len(ix)),s,*A[:,:4,:3].mean(1).T,*A[:,4:,:3].mean(1).T,v3]
        for k,b in enumerate((60,100)):
            common=valid&(np.isfinite(r[b:b+80]).reshape(2,40,-1).sum(1)>=36).all(0)
            a,_=make(z[b:b+40],common);h,w=make(z[b+40:b+80],common)
            jn=h&~a;ls=a&~h;eq=a&h;n0=h.sum(1)
            assert [int(table.loc[j,i+str(k+1)]) for i in ['old','now','add','drop','kept']]==[l.sum() for l in [a,h,jn,ls,eq]]
            edges+=h.sum()
            X.extend([n0/10,w/n0.clip(1),jn.sum(1)/10,ls.sum(1)/10,eq.sum(1)/(a|h).sum(1).clip(1)])
            if not k:
                for group in [jn,ls,eq]:
                    for win in [z[-40:-20],z[-20:]]:
                        X.append(s*(group@np.tanh(win.sum(0)/np.sqrt(20)))/group.sum(1).clip(1))
                new=X[15]
        left=A[:,4:6].mean(1);right=A[:,6:].mean(1)
        pre=(left[:,3:].mean(1)<0)&(left[:,2]>=0)
        X.extend([left[:,3],left[:,4],right[:,3],right[:,4],left[:,2],right[:,2],pre&(right[:,2]<0),pre&(right[:,2]>=0),(right[:,3:].mean(1)<0)&(right[:,2]>=0),pre&(new<0)])
        X=np.array(X).T
        if j>=21:
            rows=slice(ptr[j]-ptr[21],ptr[j+1]-ptr[21]);use=s!=0
            assert np.array_equal(f['s'][rows],s)
            assert np.array_equal(f['E'][rows,0],v3&use)
            assert np.array_equal(f['E'][rows,7],X[:,-1].astype(bool)&use)
            if use.any():
                beta=coef[(coef.m==m)&(coef.date==table.date[j])].values[0,3:].astype(float)
                prob=expit(X[use]@beta)
                worst=max(worst,abs(prob-f['probs'][rows,3][use]).max())
                g=np.mean([x.T@(expit(x@beta)-v)/len(v) for end,x,v in past if end<d],axis=0)
                g[1:]+=.05*beta[1:];grad=max(grad,abs(g).max())
                n+=len(prob)
        keep=ok&(s!=0)
        if keep.any():past.append((d+19,X[keep],(s[keep]*y[keep]<0).astype(float)))
    assert grad<2e-8 and worst<2e-8
    b=np.load('priv4/'+m+'.npz');S=b['calls'][:,0];s=f['s'];p=b['prev']
    t=(s!=0)&(p>=0)&(S[p]==s)&(S==-s)
    assert np.array_equal(t,f['gate'])
    for k,test in [(4,f['E'][:,0]),(8,f['probs'][:,3]<2/3)]:
        assert np.array_equal(np.where(t&test,s,S),f['calls'][:,k])
    print(m,'date',len(table),'archi di arrivo',edges,'probabilità',n,'scarto massimo %.3g'%worst,'gradiente %.3g'%grad,flush=True)
print('AUDIT_OK')
