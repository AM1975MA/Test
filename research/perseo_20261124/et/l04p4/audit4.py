"""Riscontro numerico separato su archi, segno V3, dati ammessi e due regressioni."""
import os
for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):os.environ[k]='1'
import pandas as pd,numpy as np
from scipy.special import expit
tr=pd.read_csv("p4/trace.csv")
assert len(tr)==204 and (tr['last']<tr.cut).all() and (tr.train_end<tr.cut).all() and (tr[tr.prev_end>=tr.cut].active==0).all()
def make(z,usable):
    ix=np.flatnonzero(usable)
    with np.errstate(invalid='ignore',divide='ignore'):
        corr=np.around(np.corrcoef(z[:,ix].T),10)
    r,c=np.where((corr>=.50)&(corr<.95));v=corr[r,c]
    order=np.lexsort((c,-v,r));r=r[order];c=c[order]
    counts=np.bincount(r,minlength=len(ix));take=np.arange(len(r))-np.repeat(counts.cumsum()-counts,counts)<10
    a=np.zeros((len(usable),len(usable)),bool);a[ix[r[take]],ix[c[take]]]=True
    return a
for m in ['TR','USA','EU']:
    q=dict(np.load('privP/'+m+'_data.npz'));f=dict(np.load('privP4/'+m+'.npz'))
    coeff=pd.read_csv('p4/coef_'+m+'.csv');cal=pd.read_csv('s3/time'+m+'.csv')
    u=np.load('privP2/'+m+'.npz')['seq'];ptr=q['ptr'];prior={};past=[[],[]]
    worst=0.;grad=0.;n=0;edges=0
    for j,d in enumerate(q['cut']):
        sl=slice(ptr[j],ptr[j+1]);ix=q['ids'][sl];r=np.diff(np.log(q['c'][d-181:d,ix]),axis=0)
        valid=(np.isfinite(r[:120]).sum(0)>=100)
        dev=np.nanstd(r[:120,valid],axis=0);valid[valid]=dev>1e-8
        t=r[:120,valid];z=np.zeros_like(r);z[:,valid]=np.clip(np.nan_to_num((r[:,valid]-np.nanmean(t,0))/np.nanstd(t,0)),-6,6)
        last=np.array([prior.get(i,0.) for i in ix]) if j and q['cut'][j-1]+19<d else np.zeros(len(ix))
        s=np.sign(last);s[~valid|(np.isfinite(r[-40:]).sum(0)<36)]=0
        # Audit labels only. Maturity for use in gradients tested separately.
        y=q['c'][d+19,ix]/q['o'][d,ix]-1;ok=np.isfinite(y)&(q['v'][d:d+20,ix]>0).all(0)
        extreme=ok&(abs(y)>=.03)
        prior=dict(zip(ix[extreme],y[extreme]))
        A=u[sl]*s[:,None,None]
        v3=(A[:,:4,1:].mean((1,2))<0)&(A[:,4:,1:].mean((1,2))>=0)
        common=valid&(np.isfinite(r[-80:]).reshape(2,40,-1).sum(1)>=36).all(0)
        a=make(z[-80:-40],common);h=make(z[-40:],common)
        own=(q['v'][d-40:d,ix]>0).all(0)&np.isfinite(q['c'][d-41:d,ix]).all(0)
        n0=a.sum(1);n1=h.sum(1);kept=(a&h).sum(1);goods=h@own.astype(int)
        per=kept/n0.clip(1);reg=goods/n1.clip(1)
        edges+=n1.sum()
        B=[np.ones(len(ix)),s,np.tanh(10*abs(last)),np.tanh(50*np.nan_to_num(r[-40:]).std(0)),*A[:,:4,:3].mean(1).T,*A[:,4:,:3].mean(1).T,v3]
        P=[n0/10,n1/10,per,per*v3];R=[own,reg,own*reg,own*reg*v3]
        X=np.array(B+P+R).T
        if j>=21:
            rows=slice(ptr[j]-ptr[21],ptr[j+1]-ptr[21]);use=s!=0
            assert np.array_equal(f['s'][rows],s)
            assert np.array_equal(f['spec'][rows],np.column_stack([n0,n1,kept,goods,own]))
            assert np.array_equal(f['P'][rows],(np.minimum(n0,n1)>=3)&(per>=.5))
            assert np.array_equal(f['R'][rows],(n1>=3)&(reg>=.8)&own)
            assert np.array_equal(f['gate'][rows],np.load('privP3/'+m+'.npz')['gate'][rows]&v3)
            for stage in (0,1):
                history=[(x,v) for end,x,v in past[stage] if end<d]
                info=tr[(tr.m==m)&(tr.stage==stage)&(tr.cut==d)].iloc[0]
                assert int(info.train)==sum(len(v) for x,v in history)
                assert int(info.positive)==sum(sum(v) for x,v in history)
                assert int(info.active)==use.sum()
                if not use.any():continue
                for l,key in enumerate(['Base','P','R','PR']):
                    cols=np.arange(11).tolist()+([11,12,13,14] if 'P' in key else [])+([15,16,17,18] if 'R' in key else [])
                    beta=coeff[(coeff.model==key)&(coeff.stage==stage)&(coeff.date==cal.date[j])].values[0,4:4+len(cols)].astype(float)
                    prob=expit(X[use][:,cols]@beta)
                    worst=max(worst,abs(prob-f['prob'][rows,l,stage][use]).max())
                    if key=='PR':
                        g=np.mean([x.T@(expit(x@beta)-v)/len(v) for x,v in history],axis=0)
                        g[1:]+=.05*beta[1:];grad=max(grad,abs(g).max())
                    n+=len(prob)
        for stage,mask,yy in [(0,ok,extreme),(1,extreme,s*y<0)]:
            use=mask&(s!=0)
            if use.any():past[stage].append((d+19,X[use],yy[use].astype(float)))
    assert grad<2e-8 and worst<2e-8
    b=np.load('priv4/'+m+'.npz');S=b['calls'][:,0];s=f['s'];p=b['prev']
    g4=f['gate']&f['P']&f['R']
    risk=f['prob'][:,3,0]*(1-2*f['prob'][:,3,1])>=.10
    for k,test in [(4,g4),(11,g4&risk)]:
        assert np.array_equal(np.where(test,s,S),f['calls'][:,k])
    print(m,'date',len(cal),'archi di arrivo',edges,'probabilità',n,'scarto massimo %.3g'%worst,'gradiente %.3g'%grad,flush=True)
print('AUDIT_OK')
