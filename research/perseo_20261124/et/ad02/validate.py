"""Public numerical checks and realized cash weights from simulated account movements."""
from pathlib import Path
import numpy as np,pandas as pd
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'out'
def both(n):
    return pd.concat([pd.read_csv(OUT/(n+k+'.csv'),float_precision='round_trip') for k in ('','_b')])
def main():
    ac=both('accounts')
    mo=both('months')
    rows=[]
    assert len(ac)==252 and len(mo)==2436
    assert not ac.duplicated(['market','rule','scenario']).any()
    assert not mo.duplicated(['market','rule','month']).any()
    for (m,r),u in ac.groupby(['market','rule']):
        def parts(n):
            return pd.read_csv(ROOT/'tables'/f'{n}_{m}_{r}.csv.gz',parse_dates=['date'],float_precision='round_trip')
        nav=parts('nav').set_index('date')
        fills=parts('orders')
        assert len(u)==6 and nav.index.is_unique and nav.index.is_monotonic_increasing
        assert np.isfinite(nav).all().all() and (nav>0).all().all()
        assert (nav.iloc[0]==10000).all() and len(fills)>0
        assert not fills.duplicated(['date','kind','ticker','scenario']).any() and fills.date.isin(nav.index[:-1]).all()
        assert not fills.ticker.str.contains('CASH_').any()
        for a in u.itertuples():
            sc=a.scenario;tr=fills[fills.scenario==sc].copy()
            fee=1.+(.003 if sc in ('cost','joint') else .0015)*tr.notional.abs()
            fee_error=(tr.fee-fee).abs().max()
            assert fee_error<1.e-7
            # At the opening mark before the day's orders, cash comes from previous settlements.
            cash=10000-(tr.notional+tr.fee).groupby(tr.date).sum().reindex(nav.index,fill_value=0.).cumsum()
            assert cash.min()>-1.e-6
            cash_open=cash.shift(1,fill_value=10000)
            risk=1-cash_open/nav[sc]
            assert risk.min()>-1.e-6 and risk.max()<1.+1.e-6
            v=nav.loc['2022':,sc];g=tr[tr.date>=v.index[0]]
            years=(v.index[-1]-v.index[0]).days/365.2425
            dc=abs((v.iloc[-1]/v.iloc[0])**(1/years)-1-a.cagr)
            dd=abs((v/v.cummax()-1).min()-a.mdd)
            assert dc<1.e-10 and dd<1.e-10 and len(g)==a.orders and (g.kind=='STOP').sum()==a.stops
            assert abs(g.fee.sum()-a.fees)<1.e-6
            err=np.nan
            if sc=='base':
                p=v.groupby(v.index.to_period('M')).first()
                y=mo[(mo.market==m)&(mo.rule==r)].sort_values('month')
                assert list(p.index[:-1].astype(str))==list(y.month)
                err=float(max(abs(np.diff(np.log(p))-y.logret)))
                assert err<1.e-10
            rows.append(dict(market=m,rule=r,scenario=sc,nav_count=len(nav),orders_all=len(tr),orders_2022=len(g),
                stops_2022=(g.kind=='STOP').sum(),error_fee=fee_error,err_cagr=dc,err_mdd=dd,err_month=err,
                min_cash=cash.min(),opening_invested=risk.loc['2022':].iloc[:-1].mean(),
                opening_cash=(1-risk.loc['2022':].iloc[:-1]).mean()))
    x=pd.DataFrame(rows)
    x.to_csv(OUT/'checks.csv',index=False,float_format='%.12g')
    print(x[['nav_count','orders_all','orders_2022','stops_2022']].sum())
    print(x[['error_fee','err_cagr','err_mdd','err_month']].max())
    p=both('plans')
    assert len(p)==2716 and p.main.sum()==2436
    assert not p.duplicated(['market','rule','date']).any()
    for row in p.itertuples():
        w=np.array([float(i) for i in row.weights.split('|')])
        assert len(set(row.names.split('|')))==row.k==len(w)
        assert np.isclose(w.sum(),1.,rtol=0,atol=1.e-10) and (w>0).all()
        if row.rule not in ('Solo','V80Raw'):
            assert row.risk_before*row.factor<=row.risk_ref+1.e-10
    for m in ['USA','EU','TR']:
        a=p[(p.market==m)&p.main].pivot(index='date',columns='rule',values='k')
        assert (a.V70<=a.V80).all() and (a.V80<=a.V90).all()
        assert (a.KOnly==a.V80).all() and (a.EqualNames==a.V80).all()
    print('AD02 and AD02B: all planned positions, monthly intervals and NAVs validated')
if __name__=='__main__':main()
