"""Verifica il libro U90 e applica il solo filtro di ammissibilità al suo flusso di ordini."""
from pathlib import Path
import sys
import numpy as np
import pandas as pd

HERE=Path(__file__).resolve().parent
PROJECT=HERE.parent
OUT=HERE/'risultati'
sys.path[:0]=[str(PROJECT/'u24'),str(PROJECT/'u92')]
from bars import metadata

FIRST=pd.Timestamp('2020-01-02')
END=pd.Timestamp('2026-11-02')


def replay(m, bps, lag, history):
    base=PROJECT/'u90/risultati'
    source=pd.read_csv(base/f'ORDINI_{m}.csv.gz',parse_dates=['date'])
    source=source.query("method=='MOMENTUM_2020' and bps==@bps and lag==@lag and date<@END")
    truth=pd.read_csv(base/f'NAV_{m}.csv.gz',parse_dates=['date']).query(
        "method=='MOMENTUM_2020' and bps==@bps and lag==@lag and date<=@END").set_index('date').nav
    split=pd.Timestamp('2026-07-01')
    tail=pd.read_csv(PROJECT/f'u87_esecuzione/NASTRO_CODA_{m}.csv.gz',parse_dates=['date'])
    tape=pd.concat([history.query('market==@m and date<@split'),tail.query('date>=@split')])
    cols=pd.Index(sorted(source.ticker.unique()))
    marks=tape.pivot(index='date',columns='ticker',values='mark').reindex(index=truth.index,columns=cols)
    valid=cols.isin(metadata(m).index)
    assert source.opening_observed.all() and truth.index[0]==FIRST and truth.index[-1]==END
    journal={day:r for day,r in source.groupby('date',sort=False)}
    cash=np.array([10000.]*3)
    units=np.zeros((3,len(cols))) # shadow ledger, parity ledger, geographic filter
    rows=[]; orders=[]; pnl=np.zeros(len(cols));fees=0.;last=None;intraday=0.
    more_than_two=0
    for i,day in enumerate(truth.index):
        raw=marks.iloc[i].to_numpy()
        assert np.isfinite(raw[np.any(units>1e-7,axis=0)]).all(),(m,bps,lag,day,cols[(~np.isfinite(raw)) & np.any(units>1e-7,axis=0)].tolist())
        px=np.nan_to_num(raw)
        value=cash+units@px
        if last is not None:
            pnl+=units[0]*(px-last)+intraday
        last=px.copy()
        intraday=np.zeros(len(cols))
        rows.append((day,*value))
        if day not in journal:
            if day<END:
                more_than_two+=int((units[0]>1e-7).sum()>2)
            continue
        r=journal[day]
        opening=r[r.kind.eq('REBALANCE')]
        stops=r[r.kind.eq('STOP')]
        assert list(r.kind)==['REBALANCE']*len(opening)+['STOP']*len(stops)
        if len(opening):
            for o in opening.itertuples():
                j=cols.get_loc(o.ticker)
                np.testing.assert_allclose(o.price,px[j],rtol=2e-8)
                units[0,j]+=o.signed_notional/o.price
                cash[0]-=o.signed_notional+o.fee
                fees+=o.fee
            units[0,np.abs(units[0])<1e-8]=0.
            # U90 publishes one open order per changed line. Preserve the target size on
            # those lines as a fraction of the decision-time NAV; untouched positions stay put.
            traded=cols.isin(opening.ticker)
            assert not opening.ticker.duplicated().any()
            target=units[0]*px/value[0]
            for book,permitted in [(1,np.ones(len(cols),bool)),(2,valid)]:
                change=np.where(traded & permitted, value[book]*target-units[book]*px,0.)
                threshold=value[book]*1e-10
                change[np.abs(change)<=threshold]=0.
                buy=change>0
                sales=change[change<0]
                if buy.any():
                    available=cash[book]-sales.sum()-len(sales)-abs(sales).sum()*bps/10000
                    capacity=max(0.,(available-buy.sum())/(1+bps/10000))
                    if change[buy].sum()>capacity:
                        change[buy]*=capacity/change[buy].sum()
                active=np.abs(change)>threshold
                assert (px[active]>0).all()
                charge=active.sum()+abs(change[active]).sum()*bps/10000
                if book==2:
                    assert valid[active].all()
                    orders.extend((day,cols[j],'REBALANCE',change[j],1+abs(change[j])*bps/10000)
                                  for j in np.flatnonzero(active))
                units[book,active]+=change[active]/px[active]
                cash[book]-=change[active].sum()+charge
        for o in stops.itertuples():
            j=cols.get_loc(o.ticker)
            ratio=-o.signed_notional/(o.price*units[0,j])
            assert 0<ratio<=1+1e-7
            q=-o.signed_notional/o.price
            intraday[j]+=q*(o.price-px[j])
            fees+=o.fee
            for book in range(3):
                x=-min(1.,ratio)*units[book,j]*o.price
                if abs(x)<=1e-7:
                    continue
                fee=1+abs(x)*bps/10000
                units[book,j]+=x/o.price
                cash[book]-=x+fee
                if book==2:
                    assert valid[j]
                    orders.append((day,o.ticker,'STOP',x,fee))
        units[abs(units)<1e-8]=0.
        assert units.min()>-1e-7 and cash.min()>-1e-4,(m,day,cash)
        more_than_two+=int((units[0]>1e-7).sum()>2)
    nav=pd.DataFrame(rows,columns=['date','shadow','parity','filtered']).set_index('date')
    errors=nav[['shadow','parity']].sub(truth,axis=0).abs().max()
    assert errors.max()<2e-4,(m,errors)
    np.testing.assert_allclose(pnl.sum()-fees,truth.iloc[-1]-10000,atol=.0002,rtol=0)
    actual=source[source.signed_notional>0]
    tags=dict(market=m,bps=bps,lag=lag)
    info=dict(**tags,**errors.to_dict(),buy_count=len(actual),permitted_buys=int(actual.ticker.isin(cols[valid]).sum()),
              post_session_over_two=more_than_two,pnl_allowed=pnl[valid].sum(),pnl_excluded=pnl[~valid].sum(),fees=fees)
    log=pd.DataFrame(orders,columns=['date','ticker','kind','notional','fee'])
    return nav.reset_index().assign(**tags),log.assign(**tags),info


if __name__=='__main__':
    data=pd.read_csv(PROJECT/'u87_esecuzione/NASTRO_STORIA.csv.gz',parse_dates=['date'])
    info=[]; navs=[]
    for m in ['USA','EU','TR']:
        for bps,lag in [(15,0),(30,0)]:
            nav,log,detail=replay(m,bps,lag,data)
            navs.append(nav)
            info.append(detail)
            if (bps,lag)==(15,0):
                log.to_csv(OUT/f'filtro_ordini_{m}.csv.gz',index=False,float_format='%.13g')
    pd.concat(navs).to_csv(OUT/'filtro_nav.csv.gz',index=False,float_format='%.13g')
    pd.DataFrame(info).to_csv(OUT/'filtro_audit.csv',index=False,float_format='%.13g')
