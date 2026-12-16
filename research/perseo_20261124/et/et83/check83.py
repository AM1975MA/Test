"""Checks on archived rows. Does not require the private price archives."""
from decision import *
def verify():
    e=read('events');d=read('decisions');a=read('accounts');f=read('forecast')
    assert len(e)==len(f)==174 and not e.duplicated(D).any() and len(a)==142
    pd.testing.assert_frame_equal(e[f.columns],f)
    assert (e.latest_close<e.date).all() and (e.latest_rank<e.date).all()
    assert ((e.last_fit<e.cut)|e.last_fit.isna()).all()
    assert not (e.plus.notna()&(e.n_fit<12)).any()
    assert len(read('prefix'))==12 and read('prefix').max_change.max()==0
    assert len(read('controls'))==36 and read('controls').nav_error.max()<2e-6
    assert len(read('dates_economy'))==35 and len(read('dates_probability'))==12
    assert ((e[['G','C','P']].gt(1e-12).sum(axis=1).ge(2)&e.complete&e.eligible)==e.gate).all()
    assert not e.loc[e.veto|~e.complete,'gate'].any()
    assert (e.gate==(e.gate & (e.action>0))).all()
    assert e.net.notna().sum()==146
    ob=read('observed_forecast')
    assert (f.gate<=ob.gate).all()
    audit=[]
    for m in M:
        nav=unzip('nav_'+m)
        tr=unzip('orders_'+m)
        dd=unzip('decisions_'+m)
        arm=a[a.market==m]
        assert len(arm)==nav.shape[1]-1 and arm.key.is_unique
        for z in arm.itertuples():
            v=nav.loc[nav.date>=z.start,z.key].to_numpy()
            assert np.all(v>0) and len(v)>1000
            assert abs((v[-1]/v[0])**(1/z.years)-1-z.cagr)<1.e-10
            assert abs(z.maxdd-np.min(v/np.maximum.accumulate(v)-1))<1.e-10
            o=tr[(tr.key==z.key)&(tr.date>=z.start)]
            assert len(o)==z.orders and abs(o.fee.sum()-z.fees)<1e-7
            impact=.0015 if z.scenario in ['base','lag'] else .003
            assert abs(o.fee-1-o.notional.abs()*impact).max()<1e-7
            if z.rule in ('UNICA','F7'):continue
            u=dd[dd.key==z.key]
            assert u.action.ne(0).sum()==z.decisions and len(u)==58
            if z.rule in ('all','gate') and pd.isna(z.omit):
                b=f[f.market==m].set_index('date').loc[u.date]
                assert np.array_equal(u.action,np.where(b['eligible' if z.rule=='all' else 'gate'],b.action,0))
        v=e[(e.market==m)&e.net.notna()]
        r=d[(d.market==m)&(d.view=='own')&(d.rule=='gate')].iloc[0]
        assert abs(r.won_pp-r.lost_pp-r.n*r.vs_keep_pp)<1e-10
        assert abs(r.avoided_pp-r.missed_pp-r.n*r.vs_all_pp)<1e-10
        assert abs(100*(v.net*v.gate).mean()-r.vs_keep_pp)<1e-10
        assert arm.err.max()<1e-7
        audit.append(dict(market=m,n_scored=len(v),n_admitted=f[f.market==m].eligible.sum(),n_path=len(arm),
            n_orders=len(tr),n_nav=len(nav),n_decisions=len(dd),max_ledger_error=arm.err.max(),n_omit=arm.omit.notna().sum()))
    print(pd.DataFrame(audit).to_string(index=False))
if __name__=='__main__':verify()
