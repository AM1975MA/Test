"""Independent extraction and refit for protocol b3d65e1. Run in ET64_ROOT after AD03 preparation."""
from pathlib import Path
import os
import numpy as np
import pandas as pd
from scipy.special import expit
from scipy.optimize import root

ROOT = Path(__file__).resolve().parent.parent
RAW = Path(os.environ["ET64_ROOT"])
MS = ['USA','EU','TR']
Y = ['STORIA','RECENTE','TEMPO','SENZA_ROSA','PIANO']

def csv(path):
    return pd.read_csv(path, float_precision='round_trip')

def audit():
    p = csv(RAW/'et12/dati/piani.csv')
    t = csv(RAW/'sviluppo/risultati/t00_rosa.csv')
    q = csv(ROOT/'et64/out/signals.csv').set_index(['market','date'])
    e = csv(ROOT/'et67/out/labels.csv').set_index(['market','date'])
    assert len(q)==len(e)==246
    assert (p.known < p.date).all() and (p.a.isna()==p.b.isna()).all()
    assert not p.duplicated(['market','date']).any()
    data=[]
    for m in MS:
        with np.load(RAW/f'et12/dati/D2/{m}.npz') as raw:
            axis=pd.Index(raw['dates'].astype('datetime64[D]').astype(str))
            names=raw['tickers']
            events=axis[raw['events'].astype(bool)]
            d1,d2=raw['d1'][0],raw['d2'][0]
        with np.load(RAW/f'et20/dati/{m}.npz') as long:
            history=pd.Index(long['dates'].astype('datetime64[D]').astype(str))
            close=long['close']
            universe=pd.Index(long['names'])
        assert history[-len(axis):].equals(axis)
        a=p.loc[p.market==m].sort_values('date')
        assert events.tolist()==a.date.tolist()
        a=a.loc[a.a.notna() & (a.date<axis[-1])]
        pairs={u.date:((u.a,u.b) if u.weight_a>=.5 else (u.b,u.a)) for u in a.itertuples()}
        monthly=a.loc[~a.date.str[:7].duplicated(),'date'].tolist()
        assert len(monthly)==82
        for mi,(dt,end) in enumerate(zip(monthly,monthly[1:]+[axis[-1]])):
            initial=pairs[dt]
            s=q.loc[(m,dt)]
            l=e.loc[(m,dt)]
            assert (s.fav,s.other)==initial and s.mi==mi==l.mi
            assert s.month==l.month==dt[:7] and s.known<dt and s.prior<dt and s.cutoff<dt
            before=[d for d in pairs if d<dt]
            prev=None if not before else pairs[max(before)]
            novel=.5 if prev is None else len(set(initial).difference(prev))/2
            lo,hi=axis.get_loc(dt),axis.get_loc(end)
            changes=[]
            for j in range(lo,hi):
                if axis[j] in pairs:
                    pair=pairs[axis[j]]
                    if pair!=initial:
                        changes.append(j)
                assert {names[d1[j]],names[d2[j]]}==set(pair)
            b=min(changes,default=hi)
            assert l.event==axis[b] and l.end==end and l.days==b-lo and l.full_days==hi-lo and l.reset==(b<hi)
            kind=-1 if b==hi else len(set(initial).difference(pairs[axis[b]]))
            rows=t.loc[(t.market==m)&(t.date==dt)&(t.position.isin([1,2]))]
            safe=(len(rows)==rows.position.nunique()==rows.ticker.nunique()==2 and
                  all(rows[col].lt(dt).all() for col in ['rank_date','prior','rank_known','plan_known']))
            outside=len(set(initial).difference(rows.ticker))/2 if safe else .5
            k=history.get_loc(dt)
            assert history[k-1]==s.cutoff
            ix=universe.get_indexer(initial)
            assert min(ix)>=0
            cp=close[k-64:k][:,ix]
            with np.errstate(divide='ignore',invalid='ignore'):
                lr=np.diff(np.where(cp>0,np.log(cp),np.nan),axis=0)
            a_minus_b=lr[:,0]-lr[:,1]
            r21=np.nansum(a_minus_b[-21:])
            vol=np.nanstd(a_minus_b,ddof=1)
            assert abs(r21-s.r21)<1e-12 and abs(vol-s.vol)<1e-12
            fragility=-abs(r21)/(vol*np.sqrt(21))
            data.append(dict(market=m,mi=mi,month=dt[:7],date=dt,end=end,event=axis[b],changes=kind,
                             reset=int(b<hi),lost=(hi-b)/(hi-lo),revisions=sum(dt<d<end for d in pairs),
                             novel=novel,usable=safe,outside=outside,fragility=fragility))
    return pd.DataFrame(data)

def predict(x,y):
    # Fit the exact score equations with two additional rows at the origin.
    train=x[:-1]
    sigma=train.std(axis=0)
    z=np.divide(x-train.mean(axis=0),sigma,out=np.zeros_like(x),where=np.ptp(train,axis=0)>0)
    design=np.vstack([np.clip(z[:-1],-3,3),np.zeros((2,x.shape[1]))])
    design=np.c_[np.ones(len(design)),design]
    label=np.r_[y,1.,0.]
    penalty=np.r_[0.,[10.]*x.shape[1]]
    def score(w):
        return design.T@(expit(design@w)-label)+penalty*w
    fit=root(score,np.zeros(design.shape[1]),method='lm',tol=1e-13)
    assert np.abs(score(fit.x)).max()<1e-9
    return expit(np.r_[1.,np.clip(z[-1],-3,3)]@fit.x)

def refit(a):
    rows=[]
    for m in MS:
        u=a.loc[a.market==m].reset_index(drop=True).copy()
        for i in range(len(u)):
            matured=u.loc[(u.mi<i-1)&(u.end<u.month[i]+'-01')]
            y=matured.reset.to_numpy()
            assert len(y)==max(i-1,0)
            p=(sum(y)+1)/(len(y)+2)
            v=(sum(y[-12:])+1)/(len(y[-12:])+2)
            u.loc[i,'recent']=v
            if i<24:continue
            base=dict(market=m,date=u.date[i],month=u.month[i],mi=i,STORIA=p,RECENTE=v,
                      duration_loss=matured.loc[matured.reset==1,'lost'].mean() if sum(y) else .5)
            for name,cols in [('TEMPO',['recent']),('SENZA_ROSA',['recent','novel','fragility']),
                              ('PIANO',['recent','outside','novel','fragility'])]:
                x=u.loc[[*matured.index,i],cols].to_numpy()
                base[name]=predict(x,y) if len(np.unique(y))>1 else p
            rows.append(base)
    return pd.DataFrame(rows)

def policies(a,f):
    old=csv(ROOT/'et67/out/decisions.csv')[['market','date','NETTO']]
    r=f.merge(a,on=['market','date','month','mi'],validate='one_to_one').merge(old,on=['market','date'],validate='one_to_one')
    assert len(r)==174
    r['alarm']=r.PIANO-r.STORIA>1e-10
    r['FILTRO']=r.NETTO & ~r.alarm
    r['recent_only']=r.NETTO & (r.RECENTE-r.STORIA<=1e-10)
    r['FUTURO']=r.NETTO & (r.reset==0)
    return r

def exact_intervals(x,k):
    n=len(x)
    rng=np.random.default_rng(701216+k)
    starts=rng.integers(0,n,size=(12000,(n+k-1)//k))
    # Each row of multiplicities represents a circular sample of the same months.
    indices=np.stack([(starts+j)%n for j in range(k)],axis=2).reshape(len(starts),-1)[:,:n]
    counts=np.zeros((len(starts),n),int)
    np.add.at(counts,(np.arange(len(starts))[:,None],indices),1)
    means=x.mean(axis=0)
    sample=counts@x.to_numpy()/n
    sd=sample.std(axis=0,ddof=1)
    z=np.divide(sample-means.to_numpy(),sd,out=np.zeros_like(sample),where=sd>1e-12)
    cutoff=np.quantile(np.abs(z).max(1),.95)
    return pd.DataFrame({'avg':means,'low':means-sd*cutoff,'high':means+sd*cutoff})

def predictive(a,z):
    x=z.loc[z.market=='TR'].set_index('month')
    diff={}
    for ctl in ['STORIA','RECENTE','TEMPO']:
        diff['Brier_'+ctl]=(x[ctl]-x.reset)**2-(x.PIANO-x.reset)**2
        if ctl!='TEMPO':
            diff['Log_'+ctl]=np.log((x.PIANO-x.reset).abs().rsub(1)/(x[ctl]-x.reset).abs().rsub(1))
            diff['MSE_'+ctl]=(x[ctl]*x.duration_loss-x.lost)**2-(x.PIANO*x.duration_loss-x.lost)**2
    history=a.loc[a.market=='TR'].set_index('month')
    past=history.lost.shift(2).expanding().mean().reindex(x.index)
    diff['MSE_mean']=(x.lost-past)**2-(x.PIANO*x.duration_loss-x.lost)**2
    return pd.DataFrame(diff)

def rebook(z):
    """Use frozen ET35 execution only. Construct targets from ET12 before viewing ET72 forecasts."""
    import sys
    sys.path.insert(0,str(RAW/'et35'))
    import common as reference
    ans=[]
    daily={}
    worst_nav=worst_fill=0.
    checked=0
    for m in MS:
        c=reference.load(m)
        nav=csv(ROOT/f'et70/tables/nav_{m}.csv.gz')
        orders=csv(ROOT/f'et70/tables/orders_{m}.csv.gz')
        s=z.loc[z.market==m].reset_index(drop=True)
        for key in ['NETTO','FILTRO','recent_only','FUTURO','UNICA','E14']:
            dist=np.full_like(c.dist,.055) if key=='UNICA' else c.dist
            target=c.unica.copy() if key=='UNICA' else c.original.copy()
            if key not in ('E14','UNICA'):
                for v in s.loc[s[key]].itertuples():
                    lo=c.days.get_loc(pd.Timestamp(v.date))
                    hi=c.days.get_loc(pd.Timestamp(v.event))
                    for j in range(lo,hi):
                        if c.v[j]==.5:continue
                        amt=np.array([.25,.75])
                        if c.susp[j].any():
                            amt=np.minimum(np.where(c.susp[j],0.,amt),.5)
                        target[j]=0.
                        target[j,c.ids[j]]=amt*c.u.factor[j]
                        target[j,c.cash]=1.-target[j].sum()
            for sc in reference.SC:
                b=reference.simulate(c,target,dist,sc)
                prices=b.c.q['O']
                qty=np.zeros_like(prices)
                np.add.at(qty,(b.i,b.j),b.v/b.px)
                market_value=np.sum(np.cumsum(qty,axis=0)[:-1]*prices[1:],axis=1)
                cash=10000.-np.bincount(b.i,b.v+b.fee,minlength=len(b.days)).cumsum()
                actual=np.r_[10000.,cash[:-1]+market_value]
                assert np.max(np.abs(actual-b.nav))<2e-6
                fees=1.+np.abs(b.v)*(.003 if sc in ('cost','joint') else .0015)
                assert np.max(np.abs(fees-b.fee))<1e-7
                d=pd.Series(actual,index=b.days)
                rule='BREVE' if key=='recent_only' else key
                expect=nav.loc[nav.rule==rule]
                assert np.array_equal(expect.date,d.index.strftime('%Y-%m-%d'))
                worst_nav=max(worst_nav,np.abs(expect[sc].to_numpy()-actual).max())
                log=orders.loc[(orders.rule==rule)&(orders.scenario==sc)].reset_index(drop=True)
                assert np.array_equal(log.date,b.days[b.i].strftime('%Y-%m-%d'))
                assert np.array_equal(log.ticker,c.names[b.j])
                assert np.array_equal(log.kind,[e['kind'] for e in b.tr])
                worst_fill=max(worst_fill,abs(log.notional-b.v).max(),abs(log.fee-fees).max())
                checked+=len(log)
                daily[m,rule,sc]=d
                for year in [2020,2022,2024]:
                    view=d.loc[str(year)+'-01-01':]
                    dt=(view.index[-1]-view.index[0]).days/365.2425
                    k=d.index.get_loc(view.index[0])
                    ans.append(dict(market=m,rule=rule,scenario=sc,year=year,
                                    cagr=(view.iloc[-1]/view.iloc[0])**(1/dt)-1,
                                    mdd=(view/view.cummax()-1).min(),orders=(b.i>=k).sum(),
                                    terminal=view.iloc[-1],fees=b.fee[b.i>=k].sum()))
    assert worst_nav<2e-6 and worst_fill<1e-7
    print('Orders/NAV differences',checked,worst_fill,worst_nav)
    return pd.DataFrame(ans),daily

def bands_check(tab,block,account):
    raw=csv(ROOT/'et70/out/intervals.csv')
    rows=raw.loc[(raw.block==block)&(raw.family==('account' if account else 'prediction'))].copy()
    rows['id']=rows.market+'_'+rows.control if account else rows.control
    assert len(rows)==len(tab)
    exact=rows.set_index('id').reindex(tab.index)
    assert exact['mean'].notna().all()
    np.testing.assert_allclose(exact['mean'],tab.avg,rtol=0.,atol=1.e-10)
    active=~exact.identical
    np.testing.assert_allclose(exact.loc[active,'lower'],tab.loc[active,'low'],rtol=0.,atol=1.e-10)
    np.testing.assert_allclose(exact.loc[active,'upper'],tab.loc[active,'high'],rtol=0.,atol=1.e-10)
    assert (exact.loc[~active,'mean']==0).all()

def inputs_check(a):
    signals=csv(ROOT/'et70/out/signals.csv')
    lab=csv(ROOT/'et70/out/labels.csv')
    key=['market','date','mi','month']
    data=a.merge(signals,on=key,validate='one_to_one').merge(lab,on=key+['end','event','reset'],suffixes=('_test',''),validate='one_to_one')
    assert len(data)==246 and (data.revisions==data.reviews).all()
    assert np.array_equal(data.kind.map({'one':1,'two':2,'same':-1}).values,data.changes_test)
    for i,j in [('mismatch','outside'),('novelty','novel'),('fragile','fragility'),('lost_test','lost')]:
        np.testing.assert_allclose(data[i],data[j],rtol=0.,atol=1.e-11)
    assert (data.usable==data.rank_ok).all()
    print('Calendar, events, features',len(data),'plans')

def compare(a,z):
    inputs_check(a)
    forecast=csv(ROOT/'et70/out/forecast.csv')
    merged=z.merge(forecast,on=['market','date','mi','month'],suffixes=('_test',''),validate='one_to_one')
    assert len(merged)==174
    errors={}
    for col in Y:
        error=abs(merged[col+'_test']-merged[col]).max()
        errors[col]=error
        assert error<1e-8
        assert abs(merged['lost_'+col]-merged[col+'_test']*merged.duration_loss).max()<1e-8
    for col in ['NETTO','alarm','FILTRO']:
        assert merged[col].equals(merged[col+'_test'])
    assert merged.BREVE.equals(merged.recent_only)
    for m in MS:
        hist=a.loc[a.market==m].reset_index(drop=True)
        for t in merged.loc[merged.market==m].itertuples():
            prev=hist.iloc[:t.mi-1]
            assert t.n==len(prev) and t.last==prev.month.iloc[-1] and t.last_end==prev.end.iloc[-1]
            assert t.last_end<t.month+'-01' and t.known<t.date
            assert t.n_events==prev.reset.sum() and abs(t.GREZZA-prev.reset.mean())<1.e-12
            assert t.MAI==0 and t.lost_MAI==0 and abs(t.lost_GREZZA-t.GREZZA*t.duration_loss)<1.e-12
            assert abs(t.lost_mean-prev.lost.mean())<1.e-12 and abs(t.severity-t.duration_loss)<1.e-12
    print('Forecast differences',errors)
    x=z.loc[z.market=='TR']
    print('TR Brier',dict(zip(Y,((x[Y].to_numpy()-x.reset.to_numpy()[:,None])**2).mean(axis=0))))
    print('TR alarm by realized event',pd.crosstab(x.alarm,x.reset))
    contrasts=predictive(a,z)
    for k in [3,6,12]:
        q=exact_intervals(contrasts,k)
        bands_check(q,k,False)
        print('Forecast intervals checked',k,len(q))

def compare_books(w,d):
    saved=csv(ROOT/'et70/out/accounts.csv')
    keys=['market','rule','scenario','year']
    s=saved.merge(w,on=keys,suffixes=('','_review'),validate='one_to_one')
    assert len(s)==216 and (s.orders==s.orders_review).all()
    assert abs(s.fees-s.fees_review).max()<2e-6 and abs(s.end_nav-s.terminal).max()<2e-6
    assert abs(s.cagr-s.cagr_review).max()<1.e-10 and abs(s.mdd-s.mdd_review).max()<1.e-10
    print('Account differences',len(s),abs(s.cagr-s.cagr_review).max(),abs(s.mdd-s.mdd_review).max())
    diffs={}
    for m in MS:
        def returns(name):
            series=d[m,name,'base'].dropna().loc['2022-01-01':]
            points=series.groupby(series.index.to_period('M')).first()
            assert len(points)==59
            return np.log(points).diff().dropna()*5800*365.2425/(series.index[-1]-series.index[0]).days
        for ctl in ['NETTO','E14','UNICA']:
            diff=returns('FILTRO')-returns(ctl)
            diffs[m+'_'+ctl]=diff
    b=pd.DataFrame(diffs)
    trim=b.apply(lambda v:v.nsmallest(55).mean())
    print('Annual log growth after deleting 3 best months, pp',trim)
    tab=csv(ROOT/'et70/out/intervals.csv')
    j=tab.loc[(tab.family=='account') & (tab.block==6)]
    np.testing.assert_allclose(trim.loc[j.market+'_'+j.control],j.no3,rtol=0.,atol=1e-10)
    for k in [3,6,12]:
        bands_check(exact_intervals(b,k),k,True)
        print('Account intervals checked',k,b.shape[1])

def subsets(z,d):
    from itertools import combinations
    out=ROOT/'et70/out'
    tables=ROOT/'et70/tables'
    sel=z.loc[(z.market=='TR')&z.NETTO]
    assert len(sel)==12
    combos={'|'.join(t) for t in combinations(sel.month,int(sel.FILTRO.sum()))}
    subset=csv(out/'subsets.csv').set_index('code')
    assert set(subset.choices)==combos and len(subset)==len(combos)
    assert subset.selected.sum()==1 and subset.loc[subset.selected,'choices'].item()=='|'.join(sel.loc[sel.FILTRO,'month'])
    ref=d['TR','FILTRO','base'].dropna()
    cal=csv(out/'calendar_TR.csv')
    assert list(cal.date)==list(ref.index.strftime('%Y-%m-%d'))
    lo=ref.index.searchsorted('2022-01-01')
    yr=(ref.index[-1]-ref.index[lo]).days/365.2425
    val=pd.concat([csv(f).set_index('day') for f in sorted(tables.glob('checknav_TR_*.csv.gz'))],axis=1)
    assert list(val.index)==list(cal.day) and sorted(val.columns)==sorted(subset.index)
    assert np.abs(val[subset.index[subset.selected][0]].to_numpy()-ref.to_numpy()).max()<2e-6
    v=val.iloc[lo:]
    gain=(v.iloc[-1]/v.iloc[0])**(1/yr)-1
    risk=(v/v.cummax()-1).min(axis=0)
    assert abs(gain-subset.cagr).max()<1.e-10 and abs(risk-subset.mdd).max()<1.e-10
    trades=pd.concat([csv(f) for f in sorted(tables.glob('checkorders_TR_*.csv.gz'))])
    assert abs(trades.fee-1-.0015*abs(trades.notional)).max()<1.e-7
    assert (trades.loc[trades.day>=lo].groupby('code').size().reindex(subset.index)==subset.orders).all()
    key=subset.index[subset.selected][0]
    ge=gain>=gain[key]-1.e-12
    both=ge&(risk>=risk[key]-1.e-12)
    saved=csv(out/'exact.csv').iloc[0]
    assert saved.at_least==ge.sum() and saved.both==both.sum() and saved.n==len(subset)
    print('Subsets, at least, both, orders',len(subset),ge.sum(),both.sum(),len(trades))

if __name__=='__main__':
    a=audit()
    forecast=refit(a)
    z=policies(a,forecast)
    compare(a,z)
    w,d=rebook(z)
    compare_books(w,d)
    subsets(z,d)

