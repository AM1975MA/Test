"""Confronti esplorativi a segnali bloccati, PIANO_EXTRA.md."""
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
import numpy as np,pandas as pd
table=[];votes=[]
for m in ['TR','USA','EU']:
    r=dict(np.load('priv2/'+m+'.npz'));x=r['X'];t=x[:,-1].astype(int)
    p=np.load('priv4/'+m+'.npz')['prev']
    y=np.load('priv3/y'+m+'.npy')
    use=(r['bits'][-1]&(1<<list(r['groups']).index('A2_dec'))!=0)&np.isfinite(y)&(np.abs(y)>=.03)
    b=np.load('privP/'+m+'.npz');calls=dict(zip(b['labels'],b['calls'].T))
    eq=calls['S']==calls['G'];switch=calls['S']!=calls['SG']
    assert not (switch&eq).any()
    for tag,where in [('agree',eq),('keep',~eq&~switch),('override',switch)]:
        mask=use&where
        votes.append(dict(m=m,status=tag,n=mask.sum(),**{k:(mask&(calls[k]*y>0)).sum() for k in ['S','G','SG']}))
    ii=np.flatnonzero(use)
    jj=np.flatnonzero(use&(p>=0)&use[p]);prev=p[jj];stable=y[jj]*y[prev]>0
    key=t[ii]*(int(x[:,2].max())+1)+x[ii,2].astype(int)
    w=1/np.bincount(key)[key];w/=np.bincount(t[ii],w)[t[ii]]
    def by(i,a):return np.bincount(t[i],a,minlength=34)
    def ratio(a,b):return np.divide(a,b,out=np.full_like(a,np.nan),where=b!=0.)
    def measure(k,h,C):
        right=calls[k]*y>0
        if h=='BA':
            return sum(50*ratio(C@by(ii,right[ii]*w*d),C@by(ii,w*d)) for d in [y[ii]>0,y[ii]<0])
        b=stable if h=='H' else ~stable
        a=b&right[prev]&((~right[jj]) if h=='H' else right[jj])
        return 100*ratio(C@by(jj,a),C@by(jj,b))
    rng=np.random.default_rng(23062)
    for L in (3,6):
        ix=(rng.integers(0,34,size=(10000,(34+L-1)//L,1))+np.arange(L))%34
        ix=ix.reshape(10000,-1)[:,:34]
        C=np.zeros((10001,34));C[0]=1;np.add.at(C,(np.arange(1,10001)[:,None],ix),1)
        for k,r0,h in [('G','I','BA'),('G','P','BA'),('SG','SI','BA'),('SG','SX','BA'),('G','S','H'),('G','S','E')]:
            d=measure(k,h,C)-measure(r0,h,C);lo,hi=np.nanquantile(d[1:],[.025/6,1-.025/6])
            table.append(dict(m=m,L=L,method=k,control=r0,metric=h,delta=d[0],lo=lo,hi=hi,nan=np.isnan(d[1:]).sum()))
pd.DataFrame(table).to_csv('p1/extra.csv',index=False,float_format='%.10g')
pd.DataFrame(votes).to_csv('p1/votes.csv',index=False)
