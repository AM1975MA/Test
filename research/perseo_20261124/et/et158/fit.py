from pathlib import Path
import numpy as np,pandas as pd,hashlib
from scipy.special import expit,logit
from scipy.optimize import brentq,root
D=Path('et158')
rows=[]
for m in ['USA','EU','TR']:
    z=dict(np.load('et157/'+m+'.npz'))
    d=dict(np.load('et148/'+m+'_daily.npz'))
    day=d['day'];assert np.array_equal(day,z['day'])
    g=np.load('et149/'+m+'_panel.npz')['gain']
    a,b=np.nonzero(d['valid']&(d['fam']>=0))
    old=np.load('et151/'+m+'_scores.npy')
    assert hashlib.sha256(old).hexdigest()==pd.read_csv('et151/lock.csv').set_index('m').loc[m,'digest']
    prob=old[:,4].astype(float)
    assert np.array_equal(prob[day[a]>='2024'],z['p'][z['valid'],1])
    assert np.array_equal(z['g'],g[z['t'],z['j']],equal_nan=True)
    use=np.isfinite(g[a,b])&(abs(g[a,b])>=.04)
    A=a[use];X=logit(prob[use].clip(1e-6,1-1e-6));Y=(g[a,b][use]>0).astype(float)
    out=z['p'][:,[0,1,0,0]].copy()
    months=day.astype('U7');test=months[z['t']]
    for month in np.unique(test):
        t=np.searchsorted(months,month)
        n=np.searchsorted(A,t-5);x=X[:n];y=Y[:n]
        assert A[n-1]+5<t and 0<y.sum()<n
        intercept=brentq(lambda c:expit(x+c).mean()-y.mean(),-40,40)
        def grad(w):
            r=expit(w[0]+x*w[1])-y
            return [r.mean(),(x*r).mean()]
        sol=root(grad,[intercept,1.])
        assert max(abs(np.array(grad(sol.x))))<1e-9
        c,s=sol.x
        ix=(test==month)&z['valid']
        u=logit(out[ix,1].clip(1e-6,1-1e-6))
        out[ix,2]=expit(intercept+u);out[ix,3]=expit(c+s*u)
        rows.append([m,month,day[t],day[A[n-1]+5],n,int(y.sum()),intercept,c,s,ix.sum()])
    assert np.isfinite(out).all() and (out==out.clip(0,1)).all()
    z.update(p=out,models=['freq','ET151','B','C'])
    np.savez_compressed(D/(m+'.npz'),**z)
pd.DataFrame(rows,columns='m month date last n up shift intercept slope valid'.split()).to_csv(D/'train.csv',index=False)
