"""Sensibilità post hoc TR. Famiglia mirata dei sette sottoinsiemi contro il residuo originale."""
import os
for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):os.environ[k]='1'
import numpy as np,pandas as pd
def cmp(c):
    with np.errstate(divide='ignore',invalid='ignore'):
        v=50*(c[...,0]/c[...,1]+c[...,2]/c[...,3])
    return v[...,:7]-v[...,7:]
v=np.load('priv3/conf.npz')
data=[]
models=['M','S','MS','R','MR','SR','MSR']
groups=['cat','common','O_dec','O_10','A2_dec','F7','no_axes']
for length in [3,6]:
    rng=np.random.default_rng(17207+length)
    N=100000
    starts=rng.integers(0,34,size=(N,(34+length-1)//length))
    idx=((starts[:,:,None]+np.arange(length))%34).reshape(N,-1)[:,:34]
    mult=np.zeros((N,34))
    np.add.at(mult,(np.arange(N)[:,None],idx),1)
    for group in groups:
        c=v['TR_'+group][:,[1,2,3,4,5,6,7,32],:]
        d=cmp(c.sum(0))
        values=cmp((mult@c.reshape(34,-1)).reshape(N,8,4))
        for k,tag in enumerate(models):
            ntests=len(groups)*len(models)
            a,b=np.nanquantile(values[:,k],[.025/ntests,1-.025/ntests])
            data.append(dict(g=group,model=tag,L=length,delta=d[k],lo=a,hi=b,missing=np.isnan(values[:,k]).sum()))
pd.DataFrame(data).to_csv('s3/multiplicity.csv',index=False,float_format='%.9g')
