"""Cross-check independently from exported scores, months and trade tapes."""
from replay import *
from dataclasses import replace
def verify():
    a=out('accounts');s=out('scores');p=out('plans')
    x=unpack('events');mon=unpack('months');act=unpack('activations');b=out('bands')
    assert len(a)==84 and len(s)==154 and len(p)==174 and len(mon)==84*58
    assert len(x)==154*14 and x.net_change.isna().sum()==8*14
    assert len(b)==144 and b.estimable.all() and len(out('checks'))==6
    assert not p.loc[~p.eligible,ALL].any().any()
    # Contract tests. Each change is paired with all other answers fixed.
    r=Response(.01,.5,.005,0.,1.,True)
    assert compose(r)==0 and compose(replace(r,relative_return=.012))==1
    assert compose(replace(r,full_incremental_cost=0.,fraction_if_chosen=.5))==.5
    assert compose(replace(r,eligible=False,cutoff=-1))==0
    assert compose(replace(r,relative_return=np.nan))==0
    assert compose(replace(r,planned_weight=.8,cutoff=.005))==0
    results=[]
    for market in M:
        sub=s[s.market==market].sort_values('date')
        q=a[a.market==market].set_index('key')
        n=unpack('nav_'+market).set_index('date')
        o=unpack('orders_'+market)
        assert n.index.is_monotonic_increasing and n.index.is_unique and n.shape[1]==28
        assert np.isfinite(n).all().all() and (n>0).all().all()
        assert np.max(n.loc[:'2022-01-03'].std(axis=1))<1e-8
        pre=o[o.date<'2022-01-03']
        ref=pre[pre.key=='hold_on'].drop(columns='key').reset_index(drop=True)
        for model in MODELS:
            net=sub[model]*sub.weight-sub.cost4
            threshold_series=net.shift().expanding(12).quantile(.75).fillna(0.)
            assert np.allclose(threshold_series,sub[model+'_q75'],rtol=0.,atol=1e-14)
            for gate in GATES:
                key=model+'_'+gate
                assert ((net>sub[key]+1e-12)==sub[key+'_full']).all()
                assert np.allclose(sub[key+'_full']/2,sub[key+'_half'])
        for key,row in q.iterrows():
            pd.testing.assert_frame_equal(pre[pre.key==key].drop(columns='key').reset_index(drop=True),ref,atol=1e-8,rtol=0.)
            v=n.loc[row.start:row.end,key]
            assert abs((v/v.cummax()-1).min()-row.maxdd)<1e-12
            assert abs((v.iloc[-1]/v.iloc[0])**(1/row.years)-1-row.cagr)<1.e-12
            h=mon[(mon.market==market)&(mon.key==key)]
            assert abs(h.log.sum()-row.log)<1.e-12
            assert np.allclose(np.diff(np.log(v.groupby(v.index.str[:7]).first())),h.log,rtol=0.,atol=1.e-12)
            tape=o[o.key==key].copy()
            oo=tape[tape.date>=row.start]
            assert len(oo)==row.orders and abs(oo.fee.sum()-row.fees)<1e-7
            assert np.allclose(oo.fee,1+oo.notional.abs()*15/10000,rtol=0.,atol=1.e-8)
            assert oo.kind.eq('STOP').sum()==row.stops and (row.stop=='on' or row.stops==0)
            tape['qty']=tape.notional/tape.price
            pos=tape.groupby(['date','ticker']).qty.sum().unstack(fill_value=0.).reindex(n.index,fill_value=0.).cumsum()
            assert pos.values.min()>-1e-7 and (pos.values>1e-7).sum(1).max()<=3
            k=act[(act.market==market)&(act.key==key)]
            assert set(k.date)==set(sub.loc[sub[row.rule]>0,'date'])
            assert len(k)==row.proposed and k.days.gt(0).sum()==row.actual
            for z in k.merge(sub[['date','challenger']],on='date',validate='1:1').itertuples():
                qty=pos.get(z.challenger,pd.Series(0.,index=pos.index))
                assert ((qty.index>=z.date)&(qty.index<z.until)&(qty>1.e-7)).sum()==z.days
        for model in MODELS[1:]:
            def diff(tag):return (q.loc[model+tag,'log']-q.loc['ET105'+tag,'log'])/row.years
            base=diff('_zero_full_on')
            for tag,num in [('_vs105',base),('_gate',diff('_q75_full_on')-base),('_size',diff('_zero_half_on')-base),('_stop',base-diff('_zero_full_off'))]:
                z=b.query('market==@market and block==6').set_index('contrast')
                assert abs(z.loc[model+tag,'value']-num)<1.e-11
        stats=out('action').query('market==@market').set_index('rule')
        for rule,d in x[x.market==market].groupby('rule'):
            assert abs(stats.loc[rule,'net']-d.net_change.mean())<1.e-12
            assert np.allclose(d.gross-d.quote,d.net_change,equal_nan=True)
            assert stats.loc[rule,'wins']+stats.loc[rule,'losses']==stats.loc[rule,'measured']
        results.append(dict(market=market,checks='passed',accounts=len(q),trades=q.orders.sum(),
                   max_error=q.err.max(),decisions=len(sub),measured=stats.loc['dynamic','n'],
                   positive_bounds=(z.lo>0).sum(),negative_bounds=(z.hi<0).sum()))
    write(results,'audit')
    print(pd.DataFrame(results).to_string(index=False))
if __name__=='__main__':verify()
