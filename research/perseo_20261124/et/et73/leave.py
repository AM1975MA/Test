"""ET75B. Replay without each active plan. Calendar-month deletions are a separate statistic."""
from base import *
from itertools import product
C=engine()
def analyze(m):
    p=get('detail').query('market==@m').sort_values('mi').reset_index(drop=True)
    if not p.DUE.any():
        assert not p.NETTO.any()
        print(m,'No intervention to omit')
        return
    c=C.load(m)
    nav=old.packed('nav_'+m,T)
    orders=old.packed('orders_'+m,T)
    orig=get('accounts').query('market==@m and year==2022 and scenario=="base"').set_index('rule')
    mask,_=old.periods(m,c)
    b=C.target(c,np.full(82,.75))
    rows=[];traces=[];paths=pd.DataFrame({'date':c.days})
    def replay(which,code,omitted='',ref=None):
        target=c.original.copy()
        flag=np.r_[np.zeros(24,bool),which][c.mi]&mask
        target[flag]=b[flag]
        x=C.simulate(c,target,c.dist)
        assert x.err<2e-6
        fills=C.fills(x).drop(columns='price')
        if ref:
            np.testing.assert_allclose(x.nav,nav[nav.rule==ref].base,atol=2e-6,rtol=0.)
            o=orders[(orders.rule==ref)&(orders.scenario=='base')][fills.columns].reset_index(drop=True)
            o.date=pd.to_datetime(o.date)
            pd.testing.assert_frame_equal(o,fills,rtol=0.,atol=1.e-7)
        paths[code]=x.nav
        traces.append(fills.assign(code=code))
        h=p[which]
        s=C.stats(x)
        rows.append(dict(market=m,code=code,omitted=omitted,n=len(h),months='|'.join(h.month),
            first_mean=h['first'].mean(),rest_mean=h.rest.mean(),total_mean=h.total.mean(),terminal=x.nav[-1],
            vs_due_pp=100*(s['cagr']-orig.loc['DUE','cagr']),vs_e14_pp=100*(s['cagr']-orig.loc['E14','cagr']),**s))
    for j in np.flatnonzero(p.DUE):
        w=p.DUE.to_numpy().copy()
        w[j]=False
        replay(w,'omit_'+p.month[j],p.month[j])
    diff=np.flatnonzero(p.DUE!=p.NETTO)
    assert len(diff)==2
    for a,both in product([0,1],repeat=2):
        w=(p.DUE & p.NETTO).to_numpy()
        w[diff]=[a,both]
        ref=next((k for k in ['NETTO','DUE'] if np.array_equal(w,p[k])),None)
        replay(w,f'pair_{a}{both}',ref=ref)
    only=p.month[p.DUE & ~p.NETTO].item()
    np.testing.assert_array_equal(paths['omit_'+only],paths.pair_00)
    out=pd.DataFrame(rows)
    save(out,'leave_'+m)
    pack(paths,'leave_nav_'+m)
    pack(pd.concat(traces,ignore_index=True),'leave_orders_'+m)
    print(out[['code','n','first_mean','rest_mean','total_mean','cagr','mdd','vs_due_pp','vs_e14_pp']].round(5).to_string(index=False))
if __name__=='__main__':
    for m in M:analyze(m)
