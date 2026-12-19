import os,sys,hashlib
sys.path.insert(0,'et149')
from panel import load
import numpy as np,pandas as pd
from pathlib import Path
from sklearn.linear_model import LogisticRegression
D=Path('et157')
names=['B','P','C','D','J']
def features(m,d,a,b):
    c,o,i=load(m)
    with np.errstate(divide='ignore',invalid='ignore'):
        v=np.log(np.where(c>0,c,np.nan))
        r=v[i]-v[i-1]
        g=np.full_like(r,np.nan);g[:-5]=c[i[5:]]/o[1:-4]-1
    ok=np.ones_like(d['valid'])
    for j in range(1,6):ok[:-j]&=d['valid'][j:];ok[-j:]=False
    g[~ok|~np.isfinite(g)|(g<=-1)]=np.nan
    assert np.allclose(g[a,b],d['gain'][a,b],atol=1e-7,equal_nan=True)
    mask=d['valid']&(d['fam']>=0)
    market=np.zeros(len(i));breadth=np.zeros(len(i))
    for j,row in enumerate(mask):
        if row.any():
            u=r[j,row];assert np.isfinite(u).all()
            market[j]=np.median(u);breadth[j]=(u>0).mean()-.5
    def roll(x):return pd.DataFrame(x).rolling(63,min_periods=42)
    w=market[:,None]
    avg=roll(r).mean().values;wm=roll(w).mean().values
    var=roll(w).var(ddof=0).values
    beta=np.clip((roll(r*w).mean().values-avg*wm)/np.maximum(var,1e-8),-5,5)
    sig=np.maximum(.005,roll(r).std().values)
    esig=np.sqrt(np.maximum(.005**2,roll(r).var(ddof=0).values+beta**2*var-2*beta*(roll(r*w).mean().values-avg*wm)))
    def pct(x):
        return pd.DataFrame(np.where(mask,x,np.nan)).rank(axis=1,pct=True).values[a,b]
    raw=[];per=[];ctx=[];res=[];terms=[]
    for h in [1,5,15]:
        change=v[i]-v[i-h]
        move=pd.Series(market).rolling(h,min_periods=1).sum().values
        u=change/(sig*np.sqrt(h));z=(change-beta*move[:,None])/(esig*np.sqrt(h))
        raw.append(u[a,b]);per.append(pct(u));res.extend([z[a,b],pct(z)])
        ctx.extend([move[a],pd.Series(breadth).rolling(h,min_periods=1).mean().values[a]])
        terms.append(beta[a,b]*move[a])
    draw=np.expm1(v[i]-pd.DataFrame(v).rolling(63,min_periods=42).max().values[i])
    for u in [sig,draw]:raw.append(u[a,b]);per.append(pct(u))
    res.extend([beta[a,b],esig[a,b]])
    return {k:np.column_stack(x) for k,x in zip(names,[raw,per,ctx,res,ctx+res+terms])}
def fit(m):
    d=dict(np.load('et148/'+m+'_daily.npz'))
    d['gain']=np.load('et149/'+m+'_panel.npz')['gain']
    day=d['day'];sel=d['fam']>=0
    a,b=np.nonzero(sel);ok=d['valid'][a,b];g=d['gain'][a,b]
    ext=np.abs(g)>=.04;up=g>0
    assert len(np.unique(np.stack([a,d['fam'][a,b]],1),axis=0))==len(a)
    old=np.load('et151/'+m+'_scores.npy')
    assert hashlib.sha256(old).hexdigest()==pd.read_csv('et151/lock.csv').set_index('m').loc[m,'digest']
    assert len(old)==ok.sum()
    F=features(m,d,a,b)
    test=(day[a]>='2024')&(day[a]<'2026-11');q=np.full((len(a),7),np.nan)
    records=[];coefs=[];month=day.astype('U7');test_month=(month>='2024')&(month<'2026-11')
    for dt in np.unique(month[test_month]):
        t=np.flatnonzero(month==dt)[0];j=np.flatnonzero(month[a]==dt)
        h=np.flatnonzero(ext&(a<=t-6));train=h[ok[h]];score=j[ok[j]]
        assert a[h].max()+5<t
        freq=(1+up[h].sum())/(2+len(h));q[j]=freq
        records.append([m,dt,day[t],day[a[h].max()+5],len(h),len(train),up[h].sum(),len(j),len(score)])
        for k,name in enumerate(names,2):
            x=F[name][train];mu=np.nanmean(x,0);sd=np.nanstd(x,0);sd[sd<1e-9]=1
            def scale(x):return np.clip(np.nan_to_num((x-mu)/sd),-4,4)
            model=LogisticRegression(C=.1,max_iter=400,tol=1e-7).fit(scale(x),up[train])
            if len(score):q[score,k]=model.predict_proba(scale(F[name][score]))[:,1]
            coefs.append([m,dt,name,model.intercept_[0],*model.coef_[0]])
    q[ok,1]=old[:,4]
    assert np.isfinite(q[test]).all() and (q[test]==np.clip(q[test],0,1)).all()
    np.savez_compressed(D/(m+'.npz'),day=day,tick=d['tick'],t=a[test],j=b[test],family=d['fam'][a[test],b[test]],valid=ok[test],g=g[test],p=q[test],models=['freq','ET151']+names)
    print(m,len(a),test.sum(),ok[test].sum(),flush=True)
    return records,coefs
if __name__=='__main__':
    records=[];coefs=[]
    for m in ['USA','EU','TR']:
        r,c=fit(m);records+=r;coefs+=c
    pd.DataFrame(records,columns='m month date last all_mature complete_mature positive test valid'.split()).to_csv(D/'train.csv',index=False)
    pd.DataFrame(coefs).to_csv(D/'coef.csv',index=False)
