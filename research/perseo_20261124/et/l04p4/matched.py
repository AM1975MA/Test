"""Descriptive equal-size random subsets. Forecasts are unchanged."""
import numpy as np,pandas as pd,subprocess
for f in ['locked','input']:subprocess.run(['sha256sum','--quiet','-c','p4/'+f+'.sha256'],check=True)
res=[];N=10000;rng=np.random.default_rng(241204)
main=pd.read_csv('p4/summary.csv')
for m in ['TR','USA','EU']:
    r=dict(np.load('priv2/'+m+'.npz'));a=dict(np.load('privP4/'+m+'.npz'));prev=np.load('priv4/'+m+'.npz')['prev']
    C=a['calls'];labels=a['labels'];M=r['X'][:,-1].astype(int);S=C[:,0]
    y=np.load('priv3/y'+m+'.npy');ex=np.isfinite(y)&(np.abs(y)>=.03);u=np.sign(y)
    for g in ['A2_dec','cat']:
        sel=(r['bits'][-1]&(1<<list(r['groups']).index(g)))!=0
        pair=sel&ex&(prev>=0)&sel[prev]&ex[prev]
        for k,base in [(2,1),(3,1),(4,1),(11,1),(11,4)]:
            use=np.flatnonzero(sel&(C[:,base]!=S))
            wanted=(C[:,k]!=S)
            assert not (sel&wanted&(C[:,base]==S)).any()
            strata=2*M[use]+(a['s'][use]>0)
            free=possible=flex=0
            samples=np.zeros((N+1,len(use)+1),dtype=bool)
            samples[0,:-1]=wanted[use]
            for z in np.unique(strata):
                cols=np.flatnonzero(strata==z);count=int(wanted[use[cols]].sum())
                if not count:continue
                possible+=1
                if count==len(cols):samples[1:,cols]=True
                else:
                    free+=1;flex+=count
                    ids=np.argpartition(rng.random((N,len(cols))),count-1,axis=1)[:,:count]
                    samples[np.arange(1,N+1)[:,None],cols[ids]]=True
                assert (samples[:,cols].sum(1)==count).all()
            b=np.flatnonzero(pair);p=prev[b]
            keys=np.full(len(y),-1,int);keys[use]=np.arange(len(use))
            st=u[p]==u[b];old=S[p]==u[p];right=S[b]==u[b]
            def score(v,w):return [(st&(v!=w)),(st&v&~w),(~st&v&w),(~st&old&right&~(v&w))]
            fixed=score(old,right)
            hit=(keys[b]>=0)|(keys[p]>=0)
            v=old[hit]^samples[:,keys[p[hit]]];w=right[hit]^samples[:,keys[b[hit]]]
            stable=st[hit]
            outcomes=[stable&(v!=w),stable&v&~w,~stable&v&w,~stable&old[hit]&right[hit]&~(v&w)]
            z=np.column_stack([f[~hit].sum()+h.sum(1) for f,h in zip(fixed,outcomes)])
            fields=['false','harm','exact','lost']
            actual=main[(main.m==m)&(main.g==g)&(main.method==labels[k])][fields].values[0]
            assert (z[0]==actual).all()
            adm=((z[1:]-z[0])*np.array([-1,-1,1,-1])>=0).all(1)
            rec=dict(m=m,g=g,rule=labels[k],pool=labels[base],available=len(use),n=wanted[use].sum(),strata=possible,free=free,flex=flex,equal_better=adm.mean() if flex else np.nan)
            for h,name in enumerate(fields):
                low,mid,high=np.quantile(z[1:,h],[.025,.5,.975])
                rec.update({name:actual[h],name+'_lo':low,name+'_median':mid,name+'_hi':high})
            res.append(rec)
pd.DataFrame(res).to_csv('p4/matched.csv',index=False,float_format='%.10g')
print('MATCHED_OK')
