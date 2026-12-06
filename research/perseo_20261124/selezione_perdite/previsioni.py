"""Media locale e controllo non condizionale sugli stessi episodi già conclusi."""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
from episodi import X, market, save

# La NAV pubblicata in U109 è arrotondata a 13 cifre significative.
ROUNDING=1e-10


def load_episodes(out,span):
    data=pd.concat([pd.read_csv(out/f'episodi_{m}_{span}.csv',parse_dates=['date','known','end','restore'])
                    for m in market.MARKETS],ignore_index=True)
    data['raw_y']=data.y
    data['y']=data.y.mask(data.y.abs()<=ROUNDING,0.)
    assert (data.known<data.date).all()
    complete=data.dropna(subset=['end'])
    assert (complete.date<complete.restore).all() and (complete.restore<complete.end).all()
    return data.sort_values(['date','market'],kind='stable').reset_index(drop=True)


def estimates(weights,y):
    norm=weights.sum()
    win=y>0
    loss=y<0
    pwin=weights[win].sum()/norm
    ploss=weights[loss].sum()/norm
    gain=np.average(y[win],weights=weights[win]) if pwin else 0
    damage=-np.average(y[loss],weights=weights[loss]) if ploss else 0
    value=pwin*gain-ploss*damage
    np.testing.assert_allclose(value,weights@y/norm,atol=1e-13)
    return dict(p_win=pwin,p_loss=ploss,p_zero=max(0.,1-pwin-ploss),
                win_size=gain,loss_size=damage,value=value,accept=bool(value>0))


def market_fraction(hist, name):
    markets=list(market.MARKETS)
    months=hist.date.dt.to_period('M')
    grid=hist.groupby([months,'market']).y.mean().unstack().reindex(columns=markets)
    grid=grid.reindex(pd.period_range(grid.index.min(),grid.index.max(),freq='M'))
    counts=grid.count()
    if counts.min()<2:
        return 0.
    mu=grid.mean().to_numpy()
    influence=grid.sub(mu,axis=1).div(counts,axis=1).fillna(0.).to_numpy()
    covariance=influence.T@influence
    for lag in range(1,6):
        cross=influence[lag:].T@influence[:-lag]
        covariance+=(1-lag/6)*(cross+cross.T)
    center=np.eye(3)-np.ones((3,3))/3
    tau=max(0.,(mu@center@mu-np.trace(center@covariance))/2)
    j=markets.index(name)
    denom=tau+max(covariance[j,j],0.)
    return tau/denom if denom>0 else 0.


def predict(data):
    complete=data.dropna(subset=['y','end',*X]).copy()
    output=[]
    for s in data.itertuples():
        hist=complete[complete.end<s.date]
        periods=hist.date.dt.to_period('M')
        nmonths=periods.nunique()
        rec=dict(date=s.date,market=s.market,last_end=hist.end.max(),n_train=len(hist),n_months=nmonths)
        x=np.array([getattr(s,key) for key in X],dtype=float)
        ok=len(hist)>=36 and nmonths>=24 and np.isfinite(x).all()
        if not ok:
            for rule in ('FILTRO','MEDIA','LOCALE','GERARCHICO'):
                output.append(dict(**rec,method=rule,formed=False,accept=False))
            continue
        base=1/periods.map(periods.value_counts()).to_numpy(dtype=float)
        z=hist[X].to_numpy(dtype=float)
        mu=np.average(z,axis=0,weights=base)
        std=np.sqrt(np.average((z-mu)**2,axis=0,weights=base))
        active=std>1e-12
        dist=np.mean(((z[:,active]-x[active])/std[active])**2,axis=1) if active.any() else np.zeros(len(hist))
        kernel=np.exp(-.5*dist)
        weights=base*kernel+12*base/base.sum()
        y=hist.y.to_numpy()
        location=hist.market.eq(s.market).to_numpy()
        local_periods=periods[location]
        fraction=market_fraction(hist,s.market)
        unc=base/base.sum()
        cond=weights/weights.sum()
        if local_periods.nunique()>=2:
            local_unc=np.zeros(len(y))
            local_unc[location]=1/local_periods.map(local_periods.value_counts()).to_numpy(dtype=float)
            local_cond=local_unc*kernel+12*local_unc/local_unc.sum()
            local_cond/=local_cond.sum()
            local_unc/=local_unc.sum()
            hybrid=(1-fraction)*cond+fraction*local_cond
        else:
            local_unc=unc
            hybrid=cond
        for rule,w in [('FILTRO',cond),('MEDIA',unc),('LOCALE',local_unc),('GERARCHICO',hybrid)]:
            output.append(dict(**rec,method=rule,formed=True,local_share=fraction if rule=='GERARCHICO' else np.nan,
                               **estimates(w,y)))
    return pd.DataFrame(output)


def main(out):
    for span in ('full','prefix'):
        data=load_episodes(out,span)
        preds=predict(data)
        if span=='full':
            full_data=data
            full_preds=preds
        else:
            keys=['date','market']
            for fields,small in [([*X,'weight','old','new','keep'],data),(['y','end','v_keep','v_change'],data.dropna(subset=['y']))]:
                a=small.set_index(keys)[fields]
                b=full_data.set_index(keys)[fields].reindex(a.index)
                pd.testing.assert_frame_equal(a,b,check_dtype=False,rtol=1e-10,atol=2e-6 if 'v_keep' in fields else 1e-10)
            assert set(data.set_index(keys).index)==set(full_data[full_data.date<='2024-06-14'].set_index(keys).index)
            for m in market.MARKETS:
                # The last local opening before the common cutoff is the prefix's final mark.
                cutoff=pd.Timestamp('2024-06-14')
                mature=full_data[(full_data.market==m)&(full_data.end<=cutoff)]
                assert set(mature.date)==set(data[(data.market==m)&data.end.notna()].date)
            chk=preds.set_index([*keys,'method']).sort_index()
            pd.testing.assert_frame_equal(chk,full_preds.set_index([*keys,'method']).loc[chk.index].sort_index(),
                                          check_dtype=False,rtol=1e-10,atol=1e-12)
        save(preds,out/f'previsioni_{span}.csv')


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('out',type=Path)
    main(p.parse_args().out)
