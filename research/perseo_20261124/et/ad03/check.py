"""Cross-check forecasts and all archived account paths. No private inputs needed."""
from pathlib import Path
import numpy as np,pandas as pd
from scipy.special import expit
from scipy.optimize import minimize
HERE=Path(__file__).resolve().parent
def read(name):return pd.read_csv(HERE/'out'/(name+'.csv'),float_precision='round_trip')
def pair(name):return pd.concat([read(name),read('b_'+name)],ignore_index=True)
def probabilities():
    X=read('signals').merge(read('labels'),on=['market','date','month'],validate='one_to_one')
    mset=['USA','EU','TR']
    f=read('forecasts')
    scores=[]
    assert len(X)==246 and len(f)==174 and f.complete.all()
    # Alternative independent implementation of point estimates with analytic gradient and BFGS.
    for mo,u in f.groupby('month'):
        h=X[(X.month<str(pd.Period(mo)-1))&(X.end<mo+'-01')]
        v=X[X.month==mo].set_index('market').loc[mset].reset_index()
        assert len(h)==3*u.train_months.iloc[0] and h.end.max()==u.last_end.iloc[0]
        u=u.set_index('market').loc[mset]
        for tag in ['base','path']:
            names=['share','m21','m63','corr','vol_ratio']+([] if tag=='base' else ['eff','smooth','protect'])
            t=h[names].mean();s=h[names].std(ddof=0).replace(0,1)
            def design(df):
                a=((df[names]-t)/s).clip(-3,3).fillna(0).to_numpy()
                return np.column_stack([a,*(df.market==m for m in mset)])
            d=design(h);z=design(v)
            reg=np.r_[np.ones(len(names)),[.1]*3]
            for label,key in [('win','p'),('cashwin','pcash')]:
                y=h[label].values
                def func(b):
                    p=d@b
                    return ((np.logaddexp(0,p)-y*p).mean()+.125*np.sum(reg*b*b),
                            d.T@(expit(p)-y)/len(p)+.25*reg*b)
                fit=minimize(func,np.zeros(len(reg)),jac=True,method='BFGS',options={'gtol':1e-10})
                err=abs(expit(z@fit.x)-u[tag+'_'+key]).max()
                assert err<1e-7,(mo,tag,label,err)
                scores.append(err)
            for label,key in [('total','delta'),('utility','score'),('asset','asset'),('floor_gain','floor')]:
                rms=h.groupby('market')[label].apply(lambda y: np.sqrt((y*y).mean()))
                y=(h[label]/h.market.map(rms)).clip(-3,3)
                w=np.linalg.solve(d.T@d+len(y)*np.diag(reg),d.T@y)
                err=abs((z@w)*rms.loc[mset]-u[tag+'_'+key]).max()
                assert err<1e-10
    for role,tag in [('Prudente','path'),('Base','base')]:
        assert np.array_equal(f[role],(f[tag+'_p']<.5)&(f[tag+'_score']<0)&(f[tag+'_votes']>=375))
    print('Independent calculation on 696 probability estimates. Max error',max(scores))
def main():
    probabilities()
    ac=pair('accounts');mo=pair('months')
    assert len(ac)==702 and len(mo)==3198
    rows=[]
    for path in sorted((HERE/'tables').glob('nav_*.csv.gz')):
        m=path.name.split('.')[0].split('_')[-1]
        nav=pd.read_csv(path,parse_dates=['date'],float_precision='round_trip')
        tr=pd.read_csv(path.with_name(path.name.replace('nav_','orders_')),parse_dates=['date'],float_precision='round_trip')
        assert set(tr.columns)=={'date','ticker','kind','notional','fee','scenario','rule'}
        assert not tr.duplicated(['rule','scenario','date','kind','ticker']).any()
        for r,q in nav.groupby('rule'):
            h=q.set_index('date')
            assert h.index.is_unique and h.index.is_monotonic_increasing
            u=mo[(mo.market==m)&(mo.rule==r)].sort_values('month')
            v=h.base.groupby(h.index.to_period('M')).first()
            assert list(v.index[:-1].astype(str))==list(u.month)
            em=max(abs(np.diff(np.log(v))-u.logret));assert em<1e-10
            for sc in h.columns.drop('rule'):
                v=h[sc];assert v.iloc[0]==10000 and v.min()>0 and np.isfinite(v).all()
                a=tr[(tr.scenario==sc)&(tr.rule==r)]
                assert a.date.isin(v.index[:-1]).all()
                ef=abs(a.fee-1-a.notional.abs()*(.003 if sc in ('cost','joint') else .0015)).max()
                cash=10000-(a.notional+a.fee).groupby(a.date).sum().reindex(v.index,fill_value=0.).cumsum()
                assert cash.min()>-1e-6 and ef<1e-7
                invest=1-cash.shift(1,fill_value=10000)/v
                assert invest.min()>-1e-6 and invest.max()<1+1e-6
                grp=ac[(ac.market==m)&(ac.rule==r)&(ac.scenario==sc)]
                assert len(grp)==3
                errs=[]
                for b in grp.itertuples():
                    s=v.loc[str(b.year):]
                    dur=(s.index[-1]-s.index[0]).days/365.2425
                    fills=a[a.date>=s.index[0]]
                    assert len(fills)==b.orders and sum(fills.kind=='STOP')==b.stops
                    assert abs(fills.fee.sum()-b.fees)<1e-6
                    errs.extend([abs((s.iloc[-1]/s.iloc[0])**(1/dur)-1-b.cagr),abs((s/s.cummax()-1).min()-b.mdd)])
                assert max(errs)<1e-10
                rows.append(dict(market=m,rule=r,scenario=sc,observations=len(v),all_orders=len(a),
                   min_cash=cash.min(),opening_invested=invest.loc['2022':].iloc[:-1].mean(),
                   fee_error=ef,return_or_dd_error=max(errs),month_error=em))
    g=pd.DataFrame(rows)
    assert len(g)==234 and not g.duplicated(['market','rule','scenario']).any()
    print('Accounts',len(g),'marks',g.observations.sum(),'simulated fills',g.all_orders.sum())
    print(g[['fee_error','return_or_dd_error','month_error']].max())
    g.to_csv(HERE/'out/checks.csv',index=False,float_format='%.13g')
if __name__=='__main__':main()
