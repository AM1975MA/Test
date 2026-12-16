"""Cross-check fits, thresholds and accounting from committed files alone."""
from shared import *
from scipy.optimize import minimize
from scipy.special import expit
from estimate import BASE,REG,REL
def packed(stem):
    return pd.concat([pd.read_csv(x) for x in sorted(T.glob(stem+'*.csv.gz'))],ignore_index=True)
def estimates():
    f=get('signals');l=get('labels')
    z=f.merge(l,on=['mi','month','market','date'],validate='one_to_one')
    assert len(z)==246 and (z.cutoff<z.date).all() and (z.known<z.date).all()
    assert z.complete.all() and z.n21.min()>=15 and z.n63.min()>=45
    forecasts=get('forecasts')
    assert len(forecasts)==522
    err=0.;ep=0.
    for i in range(24,82):
        cur=z[z.mi==i].set_index('market').loc[M]
        train=z[z.available & (z.mi+1<i) & (z.end<cur.month.iloc[0]+'-01')]
        weights=1/(3*train.groupby('market').mi.transform('size').values)
        local=np.column_stack([(train.market==m).values for m in M]).astype(float)
        for model,feat in [('BASE',BASE),('REL',REL),('REG',REG)]:
            v=forecasts.query('mi==@i and model==@model').set_index('market').loc[M]
            assert (v.n==len(train)).all() and (v.last_end==train.end.max()).all()
            x=train[feat].values
            mean=np.average(x,axis=0,weights=weights)
            sd=np.sqrt(np.average((x-mean)**2,axis=0,weights=weights))
            X=np.c_[local,((x-mean)/sd).clip(-3,3)]
            Y=np.c_[np.eye(3),((cur[feat].values-mean)/sd).clip(-3,3)]
            pen=np.array([.1]*3+[1.]*len(feat))
            def objective(b):
                u=X@b
                loss=(np.logaddexp(0,u)-u*train.win.values)@weights+.125*(b*b)@pen
                grad=X.T@(weights*(expit(u)-train.win.values))+.25*b*pen
                return loss,grad
            fit=minimize(objective,np.zeros(len(pen)),method='BFGS',jac=True,tol=1.e-10)
            assert abs(fit.jac).max()<2.e-8
            ep=max(ep,abs(expit(Y@fit.x)-v.p).max())
            rms=np.array([np.sqrt((train[train.market==m].gap**2).mean()) for m in M])
            norm=(train.gap.values/(local@rms)).clip(-3,3)
            A=np.vstack([X*np.sqrt(weights[:,None]),np.diag(np.sqrt(pen))])
            B=np.vstack([np.c_[norm,abs(norm)]*np.sqrt(weights[:,None]),np.zeros((len(pen),2))])
            pred=(Y@np.linalg.lstsq(A,B,rcond=None)[0])*rms[:,None]
            err=max(err,abs(pred-v[['gap_hat','abs_hat']].values).max())
    assert err<1.e-10 and ep<1.e-7
    d=get('directions')
    assert np.array_equal(d.DIRETTO,np.sign(d.p-.5))
    assert np.array_equal(d.MARGINE,d.DIRETTO*(d.DIRETTO*d.gap_hat>.60))
    assert np.array_equal(d.STABILE,d.MARGINE*(d.joint>=.75))
    np.testing.assert_allclose(d.joint*500,np.rint(d.joint*500))
    print('Independent fit errors',ep,err)
def audit():
    x=get('accounts');n=0;h=0
    assert len(x)==432
    for m in M:
        nav=packed('nav_'+m)
        orders=packed('orders_'+m)
        assert 'price' not in orders.columns
        n+=4*len(nav);h+=len(orders)
        for r in x[x.market==m].itertuples():
            v=nav[(nav.rule==r.rule)&(nav.date>=r.start)].set_index('date')[r.scenario]
            assert v.index.is_monotonic_increasing and v.index.is_unique and v.index[-1]==r.end
            o=orders[(orders.rule==r.rule)&(orders.scenario==r.scenario)&(orders.date>=r.start)]
            assert len(o)==r.orders and abs(o.fee.sum()-r.fees)<1e-7
            impact=.003 if r.scenario in ['cost','joint'] else .0015
            assert np.max(abs(o.fee-1.-abs(o.notional)*impact))<1e-7
            assert abs((v/v.cummax()-1).min()-r.mdd)<1e-11
            assert abs((v.iloc[-1]/v.iloc[0])**(1/r.elapsed)-1-r.cagr)<1e-11
            assert abs((abs(o.notional)/v.loc[o.date].values).sum()/r.elapsed-r.turnover)<1e-8
    print('NAV entries',n,'executions',h)
    paths=packed('random')
    for r in get('monkeys').itertuples():
        if not r.active:continue
        u=paths[(paths.market==r.market)&(paths.rule==r.rule)&(paths['sample']==r.sample)]
        assert len(u)==1000 and (u.gross>=r.mean_gross-1e-11).sum()==r.at_least_return
        assert (u.correct>=r.correct).sum()==r.at_least_hits
    assert len(get('bands'))==81
    for k in ['future_schedule','future_outcomes']:
        a=get(k);assert len(a)==72 and not a.forecast_sha256.notna().any()
def bridge():
    """Post hoc identity in annualized log points, not a causal attribution."""
    rows=[];summary=[];b=[];reg=[]
    d=get('directions').merge(get('labels')).merge(get('application'))
    for m in M:
        z=d[d.market==m].sort_values('mi')
        nav=packed('nav_'+m).pivot(index='date',columns='rule',values='base')
        t=get('accounts').query('market==@m and scenario=="base" and year==2022').set_index('rule')
        fac=100/t.elapsed.STABILE
        assert np.array_equal(z.end.values[:-1],z.date.values[1:])
        assert z.end.iloc[-1]==nav.index[-1]
        e=fac*np.log(nav.STABILE/nav.PARI)
        before=e.loc[z.date.iloc[0]]-e.loc[t.start.STABILE]
        pair=z.mean_return.to_numpy()/100
        delta=.0025*z.STABILE.to_numpy()*z.gap.to_numpy()
        gross=fac*np.log1p(delta/(1+pair))
        net=e.loc[z.end].values-e.loc[z.date].values
        total=100*np.log((1+t.cagr.STABILE)/(1+t.cagr.PARI))
        assert abs(net.sum()+before-total)<1.e-9
        q=z[['market','month','date','end','fav','other','STABILE','reset','reset_date']].copy()
        q['arithmetic_pp']=delta*100;q['gross_log_pa']=gross;q['net_log_pa']=net;q['residual']=net-gross
        rows.append(q)
        for label,s in [('all',q),('active',q[q.STABILE!=0]),('neutral',q[q.STABILE==0]),('reset',q[q.reset]),
                        ('no_reset',q[~q.reset]),('active_reset',q[q.reset&(q.STABILE!=0)]),('active_same',q[~q.reset&(q.STABILE!=0)])]:
            summary.append(dict(market=m,slice=label,n=len(s),arith_mean_pp=s.arithmetic_pp.mean(),gross=s.gross_log_pa.sum(),
                       net=s.net_log_pa.sum(),residual=s.residual.sum(),before=before if label=='all' else 0))
        for label,sub in [('main',z),('strict',z[z.strict])]:
            for active in (True,False):
                a=sub[(sub.STABILE!=0)==active]
                b.append(dict(market=m,sample=label,active=active,n=len(a),win_B=(1-a.win).sum(),freq_B=(1-a.win).mean()))
        x=get('monthly').query('market==@m and scenario=="base" and month>="2022-01"').pivot(index='month',columns='rule',values='logret')
        diff=(x.REG-x.E14)*fac
        reg.append(dict(market=m,n_diff=(z.REG!=z.DIRETTO).sum(),vs_E14=diff.sum(),no3=diff.nsmallest(55).mean()*58,
                        mdd_gain=100*(t.mdd.REG-t.mdd.E14),months='|'.join(z[z.REG!=z.DIRETTO].month)))
    save(pd.concat(rows),'bridge_months');save(summary,'bridge');save(b,'win_B');save(reg,'reg_sensitivity')
if __name__=='__main__':
    estimates();audit();bridge()
