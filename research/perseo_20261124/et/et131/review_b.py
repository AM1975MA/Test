"""Read-only ET131B replication from the ET131 forecast archive. Run from et/."""
import sys
sys.dont_write_bytecode=True
from review import ROOT, M, K, archive, matching, verify, read
import numpy as np
import pandas as pd

B=ROOT/'b'


def calibration(history,cut):
    prior=[(p,y) for end,p,y in history if end<cut]
    n=len(prior)
    if not n:
        return 0,.5,0.
    # Each observed month has total weight one. Add six neutral months.
    p=np.concatenate([np.full(6,.5)]+[p for p,y in prior])
    y=np.concatenate([np.full(6,.5)]+[y for p,y in prior])
    w=np.concatenate([np.ones(6)]+[np.full(len(y),1./len(y)) for p,y in prior])
    assert abs(w.sum()-6-n)<1.e-10
    target=np.average(y,weights=w)
    # Solve for the positive multiplier of the original odds, with bisection.
    a,b=1.e-8,1.e8
    for _ in range(70):
        m=np.sqrt(a*b)
        if np.average((p*m)/(1-p+p*m),weights=w)<target:
            a=m
        else:
            b=m
    assert abs(np.average((p*m)/(1-p+p*m),weights=w)-target)<1.e-12
    return n,target,np.log(m)


def conditional(p,i,j):
    s=p[i]*(1.-p[j])
    return s/(s+p[j]*(1.-p[i]))


def scores(y,p):
    correct=(p>.5)==y
    correct=np.where(p==.5,.5,correct.astype(float))
    bal=np.nan
    if y.any() and (~y).any():
        bal=np.average(correct,weights=np.where(y,1./y.sum(),1./(~y).sum()))
    return dict(n=len(y),up=int(y.sum()),rate=y.mean(),prob=p.mean(),pos=(p>.5).mean(),
                ties=(p==.5).mean(),hit=correct.mean(),balanced=bal,brier=np.mean((p-y)**2))


def bands(t):
    old=read(B/'bands.csv').set_index(['market','ref','block'])
    cal=pd.period_range('2024-01','2026-10',freq='M').astype(str)
    rng=np.random.default_rng(131)
    x=t[t['sample']=='main'].pivot(index='month',columns=['market','model'],values='brier')
    cols=[(m,r) for m in M for r in ('P','neutral','N','F')]
    A=np.stack([(x[m,r]-x[m,'C']).reindex(cal) for m,r in cols],axis=1)
    n=len(A)
    for k in (6,3,12):
        idx=rng.integers(n,size=(12000,int(np.ceil(n/k))))
        loc=np.arange(n)
        ids=(idx[:,loc//k]+loc%k)%n
        weights=np.zeros((12000,n))
        np.add.at(weights,(np.arange(12000)[:,None],ids),1)
        draws=(weights@np.nan_to_num(A))/(weights@np.isfinite(A))
        mid=np.nanmean(A,axis=0)
        sd=draws.std(axis=0,ddof=1)
        crit=np.percentile(np.max(np.abs(draws-mid)/sd,axis=1),95)
        for j,(m,r) in enumerate(cols):
            y=old.loc[m,r,k]
            v=np.sort(A[np.isfinite(A[:,j]),j])
            assert len(v)==y.months
            np.testing.assert_allclose([y.gain,y.omit3,y.lo,y.hi],
                [v.mean(),v[:-3].mean(),mid[j]-crit*sd[j],mid[j]+crit*sd[j]],rtol=0.,atol=1.e-10)
    print('Bands and omissions',len(old))


def main():
    for src in (ROOT/'inputs.sha256',ROOT/'locked.sha256',B/'locked.sha256'):
        verify(src)
    raw=archive()
    frozen=pd.concat([read(p) for p in sorted((ROOT/'lock').glob('prob_*.csv.gz'))],ignore_index=True)
    assert np.array_equal(frozen.row,raw[raw.ok].index)
    raw.loc[raw.ok,'P']=frozen.P.to_numpy()
    theta=read(B/'level.csv').set_index(K)
    checks=read(B/'check.csv').set_index(K)
    assert theta.index.is_unique and len(theta)==174
    assert theta.groupby(['market','cut'])[['F','c']].nunique().eq(1).all().all()
    results=[]
    maxdiff=0.
    mxc=0.
    pairs=0
    for market in M:
        history=[]
        for date,g in raw[(raw.market==market)&raw.ok].groupby('date'):
            cut=str(pd.Period(date,freq='Q').start_time.date())
            t=theta.loc[market,date]
            n,F,c=calibration(history,cut)
            assert t.months==n and t.cut==cut<=date
            last=max([e for e,_,_ in history if e<cut],default='')
            assert last==(t['last'] if pd.notna(t['last']) else '') and last<cut
            assert abs(F-t.F)<1.e-12 and abs(c-t.c)<1.e-10
            mxc=max(mxc,abs(c-t.c))
            p=g.P.to_numpy()
            C=np.exp(c)*p/(1-p+np.exp(c)*p)
            i,j=matching(g)
            pairs+=len(i)
            err=np.max(abs(conditional(C,i,j)-conditional(p,i,j)),initial=0.)
            maxdiff=max(maxdiff,err)
            assert err<1.e-12 and checks.loc[market,date].n==len(i)
            assert np.array_equal(np.sign(C[i]-C[j]),np.sign(p[i]-p[j]))
            if not g.complete.all():
                continue
            assert g.end.nunique()==1 and g.end.iat[0]>date
            for sample in ['main','reps']:
                # Only neighbour existence matters. Apply the outcome mask to
                # each distinct eligible line after selecting the neighbours.
                use=np.ones(len(g),bool) if sample=='main' else g.rep.to_numpy()
                take=use[i]&use[j]
                ids=np.union1d(i[take],j[take])
                mask=(g.valid&(g.up|g.dn)).to_numpy()
                ids=ids[mask[ids]]
                if not len(ids):
                    continue
                y=g.up.to_numpy()[ids]
                if sample=='main':
                    history.append((g.end.iat[0],p[ids],y))
                if date<'2024':
                    continue
                for label,a in [('C',C),('N',g.N.to_numpy()),('P',p),
                                ('F',np.full(len(g),F)),('neutral',np.full(len(g),.5))]:
                    results.append(dict(market=market,month=date[:7],sample=sample,model=label,
                                        **scores(y,a[ids])))
    print('Plans, maximum offset error, pairs, maximum pair error',len(theta),mxc,pairs,maxdiff)
    fresh=pd.DataFrame(results)
    keys=['market','month','sample','model']
    a=fresh.set_index(keys).sort_index()
    b=read(B/'monthly.csv').set_index(keys).sort_index()
    assert a.index.is_unique and a.index.equals(b.index)
    np.testing.assert_allclose(a.to_numpy(),b[a.columns].to_numpy(),rtol=0.,atol=1.e-10,equal_nan=True)
    groups=['market','sample','model']
    summary=read(B/'summary.csv').set_index(groups).sort_index()
    totals=fresh.groupby(groups).agg(months=('month','size'),n=('n','sum'),up=('up','sum'),
        prob=('prob','mean'),rate=('rate','mean'),pos=('pos','mean'),ties=('ties','mean'),
        hit=('hit','mean'),brier=('brier','mean'),balanced=('balanced','mean'),both=('balanced','count'))
    assert totals.index.equals(summary.index)
    np.testing.assert_allclose(totals.to_numpy(),summary[totals.columns].to_numpy(),rtol=0.,atol=1.e-10)
    print('Monthly rows, summaries',len(fresh),len(totals))
    bands(fresh)


if __name__=='__main__':
    main()
