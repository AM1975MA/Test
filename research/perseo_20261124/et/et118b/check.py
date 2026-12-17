"""Audit decision identities and prevent outcome or account fields judging local merit."""
from strategy import *
from dataclasses import replace
import numpy as np
a=read(out/'decisions.csv')
f=read(out/'attribution.csv')
s=read(base/'scores.csv')
assert a.groupby(['market','date']).size().eq(12).all()
assert len(f)==146*12 and f.paired.sum()==35*3*12
p=Plan('USA','2026-01-02','A','B')
e=Answer(p,'gross_spread','m','2025-12-29',.01)
w=replace(e,question='capital_share',value=.5)
c=replace(e,question='incremental_cost',value=.005)
g=ask_threshold(p,'zero',[])
assert decide(expected(e,w,c),g)==0 and decide(expected(replace(e,value=.011),w,c),g)==1
for bad in [replace(e,asof=p.date),replace(e,value=np.nan),replace(e,plan=replace(p,horizon='5d')),w]:
    try:expected(bad,w,c)
    except ValueError:pass
    else:raise AssertionError(bad)
for gate in models:
    z=a[a.gate==gate].merge(s[['market','date',gate+'_q75']],on=['market','date'])
    assert np.allclose(z.threshold,z[gate+'_q75'],rtol=0,atol=1e-14)
    assert ((z.margin>z.threshold+1.e-12)==z.action).all()
z=read(out/'local.csv').query("sample=='available'").merge(read(base/'forecast.csv'),on=['market','model'])
for l,r in [('skill105','skill_105'),('skill0','skill_zero'),('rho','spearman'),('mse_x','mse_y')]:
    np.testing.assert_allclose(z[l],z[r],atol=1e-11,rtol=0)
d=read(out/'decision.csv').query("sample=='available'").copy()
d=d[(d.model==d.gate)|(d.gate=='zero')].copy()
d['rule']=d.model+np.where(d.gate=='zero','_zero_full','_q75_full')
b=d.merge(read(base/'action.csv'),on=['market','rule'])
assert len(b)==18
np.testing.assert_allclose(b.utility,b.net*10000,atol=1.e-8,rtol=0.)
assert (b.changes_x==b.measured).all()
print('OK: compatibility, forecast parity, 18 controls and 1848 decisions')
