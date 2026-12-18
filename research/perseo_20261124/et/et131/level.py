"""ET131B · one historical offset, preserving every pair probability."""
from freeze import *
from scipy.optimize import brentq
import argparse
B=Path('et131/b')
def datasets():
    a=panel();p=many('et131/lock/prob_*.csv.gz')
    assert np.array_equal(a.row[a.ok],p.row)
    a.loc[a.ok,'P']=p.P.to_numpy()
    a=a.merge(history(),on=ID,validate='1:1')
    index=rd(L/'matches.csv').set_index(key+['sample'])
    for (m,t),g in a[a.ok].groupby(key,sort=True):
        g=g.reset_index(drop=True)
        s=pairs(g)
        for k in ['main','reps']:
            i,j=s[k];r=index.loc[m,t,k]
            assert len(i)==r.pairs and digest(np.c_[i,j].astype('<i4'))==r.sha256
            keep=np.zeros(len(g),dtype=bool)
            keep[i]=True;keep[j]=True
            g[k]=keep
        yield g,s['main']

def lock():
    rows=[];hist={m:[] for m in M}
    for g,_ in datasets():
        m,t,q=[g[k].iat[0] for k in ['market','date','cut']]
        h=[v for end,v in hist[m] if isinstance(end,str) and end<q]
        key0=max([end for end,_ in hist[m] if isinstance(end,str) and end<q],default='')
        assert key0<q<=t
        F=(3+sum(y.mean() for z,y in h))/(6+len(h))
        def gap(c):
            return (6*expit(c)+sum(expit(z+c).mean() for z,y in h))/(6+len(h))-F
        c=brentq(gap,-25,25) if h else 0.
        assert abs(gap(c))<1e-10
        x=expit(logit(g.P.to_numpy())+c)
        rows.append(dict(market=m,date=t,cut=q,last=key0,months=len(h),F=F,c=c,sha256=digest(x.round(12))))
        if g.complete.all():
            mask=g.main&g.valid&(g.up|g.dn)
            if mask.any():
                assert g.end.nunique()==1 and g.end.iat[0]>t
                hist[m].append((g.end.iat[0],(logit(g.P[mask].to_numpy()),g.up[mask].to_numpy())))
    assert len(rows)==174
    save(rows,B/'level.csv')
def score():
    params=rd(B/'level.csv').set_index(key)
    rows=[];checks=[]
    for g,(i,j) in datasets():
        m,t=g.market.iat[0],g.date.iat[0]
        u=params.loc[m,t];P=g.P.to_numpy()
        C=expit(logit(P)+u.c)
        assert digest(C.round(12))==u.sha256
        eps=np.max(np.abs(expit(logit(C[i])-logit(C[j]))-expit(logit(P[i])-logit(P[j]))),initial=0.)
        flip=(np.sign(C[i]-C[j])!=np.sign(P[i]-P[j])).sum()
        assert eps<1e-12 and flip==0
        checks.append(dict(market=m,date=t,n=len(i),error=eps,flips=flip))
        if not g.complete.all() or t<'2024':continue
        for pool in ['main','reps']:
            b=(g[pool]&g.valid&(g.up|g.dn)).to_numpy()
            y=g.up.to_numpy()[b]
            if not len(y):continue
            for name,r in [('P',P),('N',g.N.to_numpy()),('C',C),('F',np.full(len(P),u.F)),('neutral',np.full(len(P),.5))]:
                p=r[b];pos=.5+.5*np.sign(p-.5)
                hit=np.where(y,pos,1-pos)
                tpr=hit[y].mean() if y.any() else np.nan
                tnr=hit[~y].mean() if not y.all() else np.nan
                rows.append(dict(market=m,month=t[:7],sample=pool,model=name,n=len(y),up=y.sum(),rate=y.mean(),
                                 prob=p.mean(),pos=(p>.5).mean(),ties=(p==.5).mean(),hit=hit.mean(),brier=((y-p)**2).mean(),
                                 tpr=tpr,tnr=tnr,balanced=(tpr+tnr)/2))
    save(rows,B/'monthly.csv');save(checks,B/'check.csv')
    a=pd.DataFrame(rows)
    summary=a.groupby(['market','sample','model'],as_index=False).agg(months=('month','size'),
           n=('n','sum'),up=('up','sum'),rate=('rate','mean'),prob=('prob','mean'),pos=('pos','mean'),
           ties=('ties','mean'),hit=('hit','mean'),brier=('brier','mean'),balanced=('balanced','mean'),both=('balanced','count'))
    save(summary,B/'summary.csv')
    sub=a[a['sample']=='main']
    p=rd(O/'individual.csv').query("month>='2024' and group=='matched' and model in ['N','P','neutral']")
    check=p.merge(sub,on=['market','month','model'],validate='1:1')
    assert len(check)==len(p) and (check.n_x==check.n_y).all()
    np.testing.assert_allclose(check.brier_x,check.brier_y,atol=1.e-12,rtol=0.)
    print(summary.query("sample=='main'").to_string(index=False))
    ci=[];calendar=pd.period_range('2024-01','2026-10',freq='M').astype(str)
    columns=[];desc=[]
    for m in M:
        x=sub[sub.market==m].pivot(index='month',columns='model',values='brier')
        for ref in ['N','P','F','neutral']:
            diff=x[ref]-x.C
            desc.append(dict(market=m,ref=ref,months=len(diff),gain=diff.mean(),omit3=diff.nsmallest(len(diff)-3).mean()))
            columns.append(diff.reindex(calendar).to_numpy())
    X=np.column_stack(columns)
    rng=np.random.default_rng(131)
    for k in (6,3,12):
        n=len(X)
        R=rng.integers(n,size=(12000,(n+k-1)//k))
        idx=((R[:,:,None]+np.arange(k))%n).reshape(len(R),-1)[:,:n]
        means=np.nanmean(X[idx],axis=1)
        sd=means.std(0,ddof=1)
        assert np.isfinite(means).all() and (sd>0).all()
        c=np.quantile((abs(means-np.nanmean(X,0))/sd).max(1),.95)
        for record,s in zip(desc,sd):
            gain=record['gain']
            ci.append(dict(**record,block=k,lo=gain-c*s,hi=gain+c*s))
    save(ci,B/'bands.csv')
    print(pd.DataFrame(ci).query('block==6').to_string(index=False))
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('stage',choices=['lock','score'])
    (lock if p.parse_args().stage=='lock' else score)()
