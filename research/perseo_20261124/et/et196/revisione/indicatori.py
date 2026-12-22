"""Indicazioni dal solo NAV ET196, senza leggere i filtri né la ricerca ET196."""
import numpy as np
import pandas as pd
from pathlib import Path
from hashlib import sha256
keys=('UNICA','UO','X','F7','C')
eps=1.e-12
def check_inputs():
    for line in Path('et196/INPUT.txt').read_text().splitlines():
        h,f=line.split()
        assert sha256(Path(f).read_bytes()).hexdigest()==h,f
    data=np.load('tmp/prices_TR.npz')
    days=pd.DatetimeIndex(data['dates'])
    assert days.is_unique and days.is_monotonic_increasing and days[-1]==pd.Timestamp('2026-11-02')
    p=np.load('tmp192/piani_TR.npz')
    months=np.flatnonzero((days>='2022-01-03') & (days.month != np.roll(days.month,1)))
    assert np.array_equal(months,p['mesi']) and days[months[24]]==pd.Timestamp('2024-01-02')
    assert np.array_equal(p['r'],np.r_[71:101,171:201,271:301,0])
    mask=np.load('tmp/mask_TR.npy')
    sample=np.vstack((mask[70:100],mask[170:200],mask[270:300],np.ones(mask.shape[1],bool)))
    assert (p['w']>=0).all() and (p['w'].sum(-1)<=1+eps).all()
    for b in [0,1,4]:
        ids=p['ids'][:,b]
        assert ids.min()>=0 and ids.max()<=mask.shape[1]
        assert (sample[np.arange(91)[:,None,None],np.minimum(ids,mask.shape[1]-1)] | (ids==mask.shape[1])).all()
    return days,months,sample

def diagnostics(nav,days,months):
    assert nav.shape[:3]==(91,5,4) and nav.shape[3]==len(days)
    v=nav[...,months[0]:]
    assert np.isfinite(v).all() and v.min()>0
    years=(days[-1]-days[months[0]]).days/365.2425
    g=np.power(v[...,-1]/v[...,0],1/years)-1
    dd=np.max((np.maximum.accumulate(v,axis=-1)-v)/np.maximum.accumulate(v,axis=-1),axis=-1)
    ratio=nav[...,months[1:]]/nav[...,months[:-1]]
    ret=ratio-1
    n=len(months)-1
    avg=ret.sum(-1)/n
    sd=np.sqrt(np.sum((ret-avg[...,None])**2,axis=-1)/(n-1))
    downside=np.sqrt((np.where(ret<0,ret**2,0.)).sum(-1)/n)
    sh=avg*np.sqrt(12)/sd
    so=avg*np.sqrt(12)/downside
    np.testing.assert_allclose(np.log(ratio).sum(-1),np.log1p(g)*years,atol=2e-12,rtol=0)
    d=g-g[:,[0]]
    risk=np.max(dd-dd[:,[0]],axis=-1)
    weak=np.min(d[...,1:],axis=-1)
    relatives=np.log(ratio[:,:,0]/ratio[:,[0],0])
    ordered=np.sort(relatives,axis=-1)
    omit=relatives.sum(-1)[...,None]-relatives
    r1=ordered[...,:-1].sum(-1)+np.minimum(0,ordered[...,-1])
    r3=ordered[...,:-3].sum(-1)+np.minimum(0,ordered[...,-3:]).sum(-1)
    vs_base=g[...,0]-g[:,[0,0,4,0,0],0]
    tests=np.stack((d[...,0]>=.01-eps,g[...,0]>=g[:,[3],0]-eps,risk<=.01+eps,weak>=-eps,r3>eps,
        (vs_base>eps) | np.isin(np.arange(5),[0,3,4])),axis=-1)
    return dict(cagr=g,dd=dd,sharpe=sh,sortino=so,delta=d,risk=risk,stress=weak,r1=np.expm1(r1),r3=np.expm1(r3),
                omit=np.expm1(omit),vs_base=vs_base,tests=tests,passed=tests.all(-1),logs=np.log(ratio))

