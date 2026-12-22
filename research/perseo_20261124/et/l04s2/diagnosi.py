"""Esplorazione successiva ai quattro contrasti. Nessuna stima di nuove soglie."""
import numpy as np,pandas as pd
from scipy.stats import rankdata
rows=[];joined=[]
for m in ['TR','EU','USA']:
    data=np.load('priv2/'+m+'.npz')
    X,bits,groups,dates=[data[k] for k in ('X','bits','groups','dates')]
    month=X[:,-1].astype(int)
    fam=X[:,2].astype(int);r=X[:,4]
    y=np.load('priv2/y'+m+'.npy')
    ok=np.isfinite(y);pos=y>0;up=r>=0;ex=ok&(abs(y)>=.03)
    base={}
    def wmean(sel,v):
        j=month[sel];key=j*(1+fam.max())+fam[sel]
        w=1/np.bincount(key)[key]
        return np.sum(w*v[sel]/np.bincount(j,w)[j])/len(np.unique(j))
    for k,g in enumerate(groups):
        sel=(bits[-1]&(1<<k))>0
        test=sel&ex;obs=sel&ok
        def count(a,b):return (test&(pos==a)&(up==b)).sum()
        auc={}
        for i in range(34):
            ii=test&(month==i)
            t=pos[ii];n=t.sum();l=len(t)-n
            if n*l:
                auc[i]=(rankdata(r[ii])[t].sum()-n*(n+1)/2)/(n*l)
        base[g]=auc
        rows.append(dict(m=m,group=g,tp=count(1,1),fn=count(1,0),tn=count(0,0),fp=count(0,1),
          pos_calls=up[test].mean()*100,weighted_ext=wmean(obs,ex)*100,weighted_correct=wmean(test,pos==up)*100,
          weighted_up=wmean(test,pos)*100,informative=len(auc),auc=np.mean(list(auc.values())) if auc else np.nan))
    for g in groups:
        ref='cat' if g in ['U109','F7'] else 'common'
        both=sorted(set(base[g])&set(base[ref]))
        if both:
            v=[base[g][i] for i in both];b=[base[ref][i] for i in both]
            joined.append(dict(m=m,group=g,ref=ref,n=len(both),auc=np.mean(v),reference=np.mean(b),diff=np.mean(v)-np.mean(b),above50=sum(x>.5 for x in v)))
pd.DataFrame(rows).to_csv('s2/diagnosi.csv',index=False,float_format='%.8g')
pd.DataFrame(joined).to_csv('s2/auc.csv',index=False,float_format='%.8g')
x=pd.read_csv('priv2/baskets.csv')
diffs=[]
for m in x.m.unique():
    a=x[x.m==m].pivot(index='basket',columns='group',values='BA')
    for b in ['A2_dec','AO_dec','common']:
        delta=(a.O_dec-a[b]).dropna()
        diffs.append(dict(m=m,first='O_dec',other=b,n=len(delta),positive=(delta>0).sum(),median=delta.median()))
pd.DataFrame(diffs).to_csv('s2/comparison.csv',index=False,float_format='%.8g')
