"""Intervalli descrittivi dopo la lettura delle frequenze di common.csv."""
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
import numpy as np,pandas as pd,subprocess
subprocess.run('sha256sum --quiet -c s5/locked.sha256'.split(),check=True)
out=[]
for m in ['TR','USA','EU']:
    r=np.load('priv2/'+m+'.npz');x=r['X'];t=x[:,-1].astype(int)
    a=np.load('priv4/'+m+'.npz');day=a['day'];prev=a['prev']
    z=np.load('priv5/'+m+'.npz')['calls']
    y=np.load('priv3/y'+m+'.npy')
    keep=(r['bits'][-1]&(1<<list(r['groups']).index('A2_dec'))!=0)&(abs(y)>=.03)&np.isfinite(y)
    for scope in ['all','disjoint']:
        mask=keep&(prev>=0)&keep[prev]
        if scope=='disjoint':mask&=day>day[prev]+19
        i=np.flatnonzero(mask);p=prev[i];st=y[p]*y[i]>0;ok=z[p,0]*y[p]>0
        S=z[i,0]*y[i]>0;D=z[i,3]*y[i]>0
        rng=np.random.default_rng(17209)
        for L in [3,6]:
            idx=(rng.integers(0,34,size=(10000,(34+L-1)//L,1))+np.arange(L))%34
            idx=idx.reshape(10000,-1)[:,:34]
            for group,select in zip(['stable_correct','stable_wrong','reverse','total'],[st&ok,st&~ok,~st,np.ones(len(i),bool)]):
                counts=np.bincount(t[i],select,minlength=34)
                net=np.bincount(t[i],select*(D.astype(int)-S),minlength=34)
                with np.errstate(divide='ignore',invalid='ignore'):boot=100*net[idx].sum(1)/counts[idx].sum(1)
                lo,hi=np.nanquantile(boot,[.025/4,1-.025/4])
                out.append(dict(m=m,scope=scope,L=L,group=group,n=select.sum(),S=(S&select).sum(),D=(D&select).sum(),
                    gain=(D&~S&select).sum(),loss=(S&~D&select).sum(),delta=100*net.sum()/counts.sum(),lo=lo,hi=hi,nan=np.isnan(boot).sum()))
pd.DataFrame(out).to_csv('s5/matched.csv',index=False,float_format='%.10g')
