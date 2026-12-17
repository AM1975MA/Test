"""Cross-check released panels and accounts. No raw price reconstruction."""
from freeze import *
import numpy as np
from itertools import product
f=load('forecast')
o=load('outcome')
d=f.merge(o,on=key+['ticker'],validate='1:1')
assert len(d)==120814 and d.ok.sum()==84278 and d.up.sum()==5811
assert not (d.up & (~d.valid|d.dn)).any()
assert (d.up & d.held).sum()==94
assert d.groupby(key).size().groupby(level=0).nunique().eq(1).all()
choices=pd.read_csv(out/'choices.csv').sort_values('slot')
mapping=choices.groupby(key+['rose','selector']).ticker.agg(tuple).to_dict()
counts=[]
for (m,date),g in d.groupby(key):
    v=[i for i in g.itertuples() if i.rep and i.ok and i.rep_vol and np.isfinite(i.p+i.sign)]
    funcs=dict(O=lambda i:i.position,P=lambda i:-i.p,S=lambda i:-i.sign,V=lambda i:i.rep_vol)
    def take(v,k,n):return sorted(v,key=lambda i:(funcs[k](i),i.position,i.ticker))[:n]
    for r,s in product('OPV','OPS'):
        a=take(v,r,10)
        pair=take(a,s,2)
        assert tuple(i.ticker for i in pair)==mapping[m,date,r,s]
        if g.complete.all():
            counts.append([m,date[:7],r+s,sum(i.up for i in pair),sum(i.dn for i in pair),sum(i.valid for i in pair)])
    for k,j in [('O','position'),('P','rep_p'),('V','rep_vol')]:
        for n in (10,2):
            orig=set(g.loc[g[j].between(1,n),'ticker'])
            alt=set(i.ticker for i in take(v,k,n))
            if orig!=alt:print('Different lists',m,date,k,n,len(alt-orig),bool(g.complete.all()))
cols=['market','month','rule','up','dn','valid']
x=pd.DataFrame(counts,columns=cols).sort_values(cols).reset_index(drop=True)
pd.testing.assert_frame_equal(x,pd.read_csv(out/'months.csv')[cols])
print('All 1566 pairs and 1530 monthly results verified')
a=Path('et118/out')
def data(n):return pd.concat([pd.read_csv(x,float_precision='round_trip') for x in sorted(a.glob(n+'*.csv.gz'))],ignore_index=True)
b=pd.read_csv(a/'accounts.csv')
mon=data('months')
assert len(b)==84
for m,h in b.groupby('market'):
    nav=data('nav_'+m).set_index('date')
    orders=data('orders_'+m)
    for r in h.itertuples():
        v=nav.loc[r.start:r.end,r.key]
        trades=orders[(orders.date>=r.start)&(orders.key==r.key)]
        logs=mon[(mon.market==m)&(mon.key==r.key)].sort_values('month').log
        np.testing.assert_allclose(np.diff(np.log(v.groupby(v.index.str[:7]).first())),logs,atol=1.e-12,rtol=0.)
        np.testing.assert_allclose([r.cagr,r.maxdd,r.fees,r.orders,r.stops],[(v.iloc[-1]/v.iloc[0])**(1/r.years)-1,(v/v.cummax()-1).min(),(trades.notional.abs()*.0015+1).sum(),len(trades),(trades.kind=='STOP').sum()],atol=1.e-8,rtol=0.)
print('ET118',len(b),'paths',b.orders.sum(),'trades verified')
