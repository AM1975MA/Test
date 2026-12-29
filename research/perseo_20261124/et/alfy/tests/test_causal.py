import numpy as np
from numpy.testing import assert_allclose as eq
import polars as pl
from datetime import date, datetime, timezone
import pytest
from src.data import C,freeze,SCHEMA
from src.noise import simulate,fit_predict,auditpath
from src.pipeline import panel,section,outcomes
from src.targets import forward
from src.universe import winners
from src.validation import folds

def sample():
    return simulate(270,600,26)

def test_revisions():
    d=date(2020,1,6)
    def utc(h):
        return datetime(2020,1,6,h,tzinfo=timezone.utc)
    a=dict(date=d,universe='TR',listing_id='A',ticker='A',isin=None,mic='XETR',currency='EUR',
           open=11.,high=40.,low=10.,close=12.,adj_close=None,volume=100,
           cash_dividend=0.,split_ratio=1.,asset_class=None,is_leveraged_or_inverse=False,
           is_member=True,status='ACTIVE',known_at=utc(17))
    r=pl.DataFrame([a,dict(a,known_at=utc(18),close=15.),dict(a,known_at=utc(21),close=35.)],schema=SCHEMA)
    cal=pl.DataFrame({'date':[d],'cutoff':[utc(18)]})
    assert freeze(r,cal,'TR')['close'].to_list()==[15.]
    with pytest.raises(ValueError): freeze(pl.concat([r,r]),cal,'TR')
    with pytest.raises(ValueError): freeze(r,cal,'USA')
    with pytest.raises(ValueError): freeze(r.drop('volume'),cal,'TR')

@pytest.mark.parametrize('mode',['truncate','mutate'])
def test_invariance(mode):
    p=sample()
    original=panel(p)
    cut=504
    if mode=='truncate':
        p={k:a[:cut+1] if a.ndim==2 else a for k,a in p.items()}
    else:
        for k in ['open','high','low','close']:
            p[k][cut+1:]*=np.arange(1,27)+3
        p['volume'][cut+1:]=0
        p['status'][cut+1:]='DELISTED'
        p['cash_dividend'][cut+1:]=1
    other=panel(p)
    for i in [1,4]:
        for k,y in original[i].items():
            eq(y[:cut+1],other[i][k][:cut+1],rtol=0,atol=0)
    for i in [2,3]:
        eq(original[i][:cut+1],other[i][:cut+1],rtol=0,atol=0)
    for h in [5,21]:
        fit,block=next(folds(h,1008))
        preds=[]
        for a in [original,other]:
            rows={}
            for t in np.r_[fit,cut]:
                s=section(a,t)
                rows[t]=s['X'],outcomes(a,t,h,s)
                if t==cut:
                    for k,v in s.items():
                        eq(v,section(original,t)[k],atol=1e-12,rtol=1e-12)
            preds.append(fit_predict(rows,fit,[cut])[cut])
        eq(*preds,atol=1e-12,rtol=1e-12)

@pytest.mark.parametrize('h',[5,21])
def test_time(h):
    p=sample()
    a=panel(p)
    s=section(a,300)
    ix=s['ix']
    actual=outcomes(a,300,h,s)
    expected=p['open'][301+h,ix]/p['open'][301,ix]-1
    eq(actual[:,0],expected)
    hist=np.diff(p['close'][48:301,ix],axis=0)/p['close'][48:300,ix]
    eq(actual[:,1],expected/hist[-21:].std(axis=0,ddof=1)/np.sqrt(h))
    u=np.linalg.eigh(np.cov(hist.T))[1][:,-3:]
    eq(actual[:,2],expected-u@(u.T@expected),atol=1e-12)
    eq(u.T@actual[:,2],0,atol=1e-12)
    assert np.isnan(forward(a[0],599-h,h,ix)).all()
    assert np.isfinite(forward(a[0],598-h,h,ix)).all()
    p['open'][301+h,0]=np.nan
    altered=panel(p)
    eq(section(altered,300)['ix'],ix)
    assert np.isnan(outcomes(altered,300,h,s)[:,2]).all()
    for train,test in folds(h,1008):
        assert np.all(np.diff(train)==h) and np.all(np.diff(test)==h)
        assert train[-1]+1+h+h<test[0] and test[-1]+1+h<1008

def test_actions():
    p=sample()
    for k in ['open','high','low','close']:
        p[k][:,0]=100.
        p[k][303:,0]=50.
    p['cash_dividend'][301,0]=99.
    p['split_ratio'][303,0]=2.
    p['cash_dividend'][304,0]=1.
    a=panel(p)
    eq(a[0]['ret'][303,0],0.)
    eq(forward(a[0],300,5,[0]),[.02])
    assert np.isnan(a[4]['spread_bps'][305,0])
    p['status'][305,0]='DELISTED'
    p['open'][306,0]=1.
    eq(forward(panel(p)[0],300,5,[0]),[.02])
    p['status'][305:307,0]='SUSPENDED'
    assert np.isnan(forward(panel(p)[0],300,5,[0])).all()

def test_filters():
    p=sample()
    p['is_member'][300,0]=np.nan
    p['is_leveraged_or_inverse'][300,1:3]=[1,np.nan]
    p['volume'][280:301,3]=0
    p['high'][294,4]=0
    p['status'][301,5]='MISSING'
    a=panel(p)
    assert not a[3][300,:5].any() and a[3][300,5] and not a[3][301,5]
    eq(a[2][300,5],(p['close'][280:301,5]*p['volume'][280:301,5]).mean())
    assert np.isnan(a[1]['mom252'][500,4])
    assert not a[3][:252].any()

def test_clones():
    x,y=np.linalg.qr(np.random.default_rng(16).normal(size=(63,2)))[0].T
    r=np.column_stack([x,x+.15*y,x+.30*y,-x])
    rho=np.corrcoef(r.T)
    assert rho[0,1]>.98 and rho[1,2]>.98 and rho[0,2]<.98
    for v in [[4,7,5,10],[4,7,7,10]]:
        keep,_,_=winners(r,np.array(v),np.ones(4,bool),np.array(['A','B','C','D']))
        eq(keep,[1,3])

def test_spread_features():
    p=sample()
    a=panel(p)
    c=np.log(p['close'][279:300])
    mid=np.log(p['high'][279:301]*p['low'][279:301])*.5
    bps=np.sqrt(np.maximum(0,4*((c-mid[:-1])*(c-mid[1:])).mean(axis=0)))*10000
    for k in (1,2,3):
        eq(a[4][f'cost_{k}x_bps'][300],k*(bps/2+5),atol=1e-8)
    for n in (5,21,63,126,252):
        eq(a[1][f'mom{n}'][300],p['close'][300]/p['close'][300-n]-1,atol=1e-13)
    eq(a[1]['high252'][300],p['close'][300]/p['close'][49:301].max(axis=0)-1,atol=1e-13)
    s=section(a,300)
    eq(s['X'].mean(axis=0),0,atol=1e-11)

def test_scale():
    a=panel(simulate(984,280,1000))
    s=section(a,252)
    assert 900<len(s['ix'])<=1000
    eq(s['B'].T@s['B'],np.eye(3),atol=1e-12)
    assert np.isfinite(outcomes(a,252,21,s)).all()

def test_repeat():
    assert auditpath(0)==auditpath(0)
