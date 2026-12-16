"""Public numerical checks. Separate likelihood calculation, calendar and ledger verification."""
from base04 import *
from scipy.special import expit
from scipy.optimize import least_squares
def pair(name):
    return pd.concat([get(name),get('early_'+name)],ignore_index=True)
def probabilities():
    signals=get('signals')
    ep=get('episodes')
    y=ep[['market','month','end','Solo_depth']].copy()
    y['event']=y.Solo_depth>.05
    x=signals.merge(y,on=['market','month'],validate='one_to_one')
    x=x.merge(get('early_inputs'),on=['market','month','date'],validate='one_to_one')
    co=get('early_forecasts')
    assert np.array_equal(co.usable,co.eligible)
    assert (co.observed<co.act).all() and (co.date<co.observed).all()
    assert x.cutoff.lt(x.date).all() and x.date.lt(x.end).all()
    errs=[];depth_errors=[]
    for early,models,f in [(False,{'Risk':FEATURES,'Vol':['lnvol']},get('forecasts')),
                         (True,{'Start':['lnvol'],'Live':['lnvol','current','observed_depth'],'Distance':['current']},co)]:
        for mo,t in f.groupby('month'):
            h=x[(x.month<str(pd.Period(mo)-1))&(x.end<mo+'-01')]
            u=x[x.month==mo].set_index('market').loc[M].reset_index()
            if early:h=h[h.eligible]
            t=t.set_index('market').loc[M]
            ok=u.eligible.to_numpy() if early else np.ones(3,bool)
            n=len(h);cnt=h.groupby('market').size()
            w=np.array([1/(3*cnt[m]) for m in h.market])
            check=h.groupby('market').event.agg(['sum','size']).loc[M]
            hist=(check['sum']+1)/(check['size']+2)
            np.testing.assert_allclose(t.Freq_p.values[ok],hist.values[ok],atol=1.e-12,rtol=0.)
            for tag,F in models.items():
                mu=h[F].mean();s=h[F].std(ddof=0)
                if early:
                    mu=h.groupby('market')[F].mean().mean()
                    s=np.sqrt(((h[F]-mu)**2).mul(w,axis=0).sum())
                def mat(frame):
                    z=((frame[F]-mu)/s.replace(0,1)).fillna(0.).clip(-3,3)
                    return np.column_stack([z,pd.get_dummies(frame.market)[M].to_numpy(float)])
                H=mat(h);U=mat(u);events=h.event.to_numpy(float)
                reg=np.r_[np.full(len(F),.25),np.zeros(3)]
                def grad(b):
                    v=H.T@(w*(expit(H@b)-events))+reg*b
                    v[-3:]+=(2*expit(b[-3:])-1)/n
                    return v
                b=least_squares(grad,np.zeros(len(reg)),gtol=1e-13,xtol=1e-13,ftol=1e-13).x
                p=expit(U@b)
                errs.extend(abs(p[ok]-t[tag+'_p'].values[ok]))
                assert np.array_equal(t[tag].values,(p>=1/3)&ok)
                if not early:
                    v=np.column_stack([h.Solo_depth,np.maximum(h.Solo_depth-.05,0.)])
                    b=np.linalg.lstsq(np.vstack([H,np.sqrt(n)*np.eye(len(reg))[:-3]]),
                        np.vstack([v,np.zeros((len(F),2))]),rcond=None)[0]
                    depth_errors.extend(abs(np.clip(U@b,0,1)-t[[tag+'_d',tag+'_e']].values).ravel())
    print('Recomputed',len(errs),'fitted probabilities and',len(depth_errors),'continuous estimates. Errors',max(errs),max(depth_errors))
    assert max(errs)<1e-6 and max(depth_errors)<1e-10
    for target,ev,sn in [('joined','event','alerts'),('early_joined','event','early_scores')]:
        v=get(target)
        if target.startswith('early'):v=v[v.usable]
        for a in get(sn).itertuples():
            if a.rule.startswith('Matched'):continue
            u=v[v.market==a.market]
            assert u[a.rule].sum()==(a.alerts if sn=='early_scores' else a.alarms)
            assert (u[a.rule]&u[ev]).sum()==(a.hits if sn=='early_scores' else a.tp)
    print('Alert and hit counts match')
def main():
    probabilities()
    ac=pair('accounts');mo=pair('months')
    assert len(ac)==810 and len(mo)==3690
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
    assert len(g)==270 and not g.duplicated(['market','rule','scenario']).any()
    print('Accounts',len(g),'marks',g.observations.sum(),'simulated fills',g.all_orders.sum())
    print(g[['fee_error','return_or_dd_error','month_error']].max())
    g.to_csv(HERE/'out/checks.csv',index=False,float_format='%.13g')
if __name__=='__main__':main()
