"""Verify the frozen ET78 experiment from orders, NAVs and deduplicated draws."""
from diagnosis import *
from math import comb

def verify_path(t):
    err=0.;orders=0;names=set()
    for name,p in t.groupby('archive'):
        names.add(name)
        ix=p.drop_duplicates('trial').sort_values('position')
        with np.load(P/'tables'/name,allow_pickle=False) as a:
            assert np.array_equal(ix.trial,a['trials']) and np.array_equal(ix.position,np.arange(len(ix)))
            date=pd.DatetimeIndex(a['date'])
            i=date.searchsorted('2022-01-01')
            v=a['nav'][:,i:]
            assert date[-1]==pd.Timestamp('2026-11-02') and date.is_monotonic_increasing and date.is_unique
            assert np.all(v>0) and np.isfinite(v).all()
            years=(date[-1]-date[i]).days/365.2425
            cagr=np.power(v[:,-1]/v[:,0],1/years)-1
            mdd=(v/np.maximum.accumulate(v,axis=1)-1).min(axis=1)
            err=max(err,np.max(abs(cagr-ix.cagr)),np.max(abs(mdd-ix.mdd)))
            assert np.max(abs(v[:,-1]-ix.terminal))<2e-6
            off=a['offsets']; days=a['day'];amt=a['notional'];fee=a['fee']
            assert off[0]==0 and off[-1]==len(days)==len(amt)==len(fee)
            assert np.max(abs(fee-1-np.abs(amt)*.0015))<1e-7
            assert np.array_equal(np.add.reduceat((days>=i).astype(int),off[:-1]),ix.orders)
            assert a['ticker'].max()<len(a['tickers']) and days.max()<len(date)
            orders+=len(days)
    assert err<1.e-10
    return dict(max_diff=err,fills_all_years=orders,archives=len(names))

def check():
    rows=[];verified=[]
    summary=rd('random').set_index(['market','rule'])
    assert len(summary)==9
    accounts=rd('accounts').query('year==2022 and scenario=="base"').set_index(['market','rule'])
    for j,m in enumerate(M):
        a=rd('choices').query('market==@m').sort_values('mi').reset_index(drop=True)
        for k,r in enumerate(D):
            allowed=np.flatnonzero(a[D[k-1]]) if k else np.arange(len(a))
            select=np.flatnonzero(a[r])
            s=summary.loc[m,r];u=accounts.loc[m,r];e=accounts.loc[m,'E14']
            assert np.isin(select,allowed).all() and s.chosen==len(select) and s.available==len(allowed)
            assert int(s.possibilities)==comb(len(allowed),len(select)) or abs(s.possibilities/comb(len(allowed),len(select))-1)<1e-14
            assert abs(u.cagr-s.observed)<1.e-10 and abs(u.mdd-s.mdd)<1.e-10
            tag=dict(market=m,rule=r,available=len(allowed),chosen=len(select),observed=u.cagr*100,mdd=u.mdd*100,e14=e.cagr*100)
            if len(select) in [0,len(allowed)]:
                assert s.trials==0 and s.distinct==0 and abs(u.cagr-e.cagr)<1.e-10
                rows.append(dict(**tag,draws=0,distinct=0))
                continue
            t=pd.read_csv(P/'tables'/f'sim_{m}_{r}.csv.gz',float_precision='round_trip')
            assert np.array_equal(t.draw,np.arange(1000)) and s.trials==1000
            assert t.error.max()<2e-6 and np.isfinite(t.cagr).all()
            rng=np.random.default_rng([781216,j,k])
            months=a.month.to_numpy()
            draw=['|'.join(months[np.sort(rng.choice(allowed,len(select),replace=False))]) for _ in range(1000)]
            assert list(t.choices)==draw and t.choices.nunique()==t.trial.nunique()==s.distinct
            assert len(t.drop(columns='draw').drop_duplicates())==s.distinct
            assert list(t.trial)==list(pd.factorize(np.array(draw))[0])
            beats=t.cagr>=u.cagr-1e-10
            safe=t.mdd>=u.mdd-1e-10
            assert beats.sum()==s.at_least and (beats&safe).sum()==s.both
            np.testing.assert_allclose(t.cagr.quantile([.05,.5,.95]),[s.q05,s['median'],s.q95],atol=1.e-10,rtol=0.)
            verified.append(dict(market=m,rule=r,distinct=t.trial.nunique(),**verify_path(t)))
            rows.append(dict(**tag,draws=len(t),distinct=t.trial.nunique(),at_least=beats.sum(),both=(beats&safe).sum(),
                    median=t.cagr.median()*100,p05=t.cagr.quantile(.05)*100,p95=t.cagr.quantile(.95)*100,
                    at_least_e14=(t.cagr>=e.cagr-1e-10).sum(),equal=(abs(t.cagr-u.cagr)<=1e-10).sum()))
    assert sum(v['draws'] for v in rows)==7000
    print(save(rows,'comparisons').round(3).to_string(index=False))
    print(save(verified,'verification').to_string(index=False))
if __name__=='__main__': check()
