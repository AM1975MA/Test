"""ET89B. Event and account reconciliation. Not an additional allocation rule."""
from account import *
from scipy.special import expit
def event_audit():
    logs=[];outs=[];summ=[]
    allsig=read('results');coefs=read('model').set_index(['market','quarter'])
    forecasts=unpack('probability')
    bydate={k:f for k,f in forecasts.groupby(K)}
    clock=read('clock')
    assert (clock.last_close<clock.date).all() and (clock.latest_plan<clock.date).all() and (clock.last_mature<clock.cut).all()
    assert len(allsig)==348 and not allsig.duplicated(K+['ticker']).any()
    checks=read('controls');assert len(checks)==24 and checks.max_error.max()<2e-6
    from sklearn.metrics import brier_score_loss
    db=panel()
    for m in M:
        raw=z.carica(m);names=pd.Index(raw['names']);day=pd.DatetimeIndex(raw['dates'])
        a=allsig.query('market==@m')
        loss=read('skill').query('market==@m and group=="F7" and sample=="all"')
        valid=a.query('scored')
        assert valid.groupby(K).size().eq(2).all()
        for name in ['full','vol','freq']:
            val=brier_score_loss((valid.relative<=-.05).astype(int).values,valid[name].values)
            assert abs(val-loss[loss.model==name].brier.iat[0])<1e-12
        for flag,g in valid.groupby('full_chosen'):
            summ.append(dict(market=m,alert=flag,n=len(g),up=(g.relative>=.05).sum(),down=(g.relative<=-.05).sum(),
                flat=(g.relative.abs()<.05).sum(),large=(g.relative.abs()>=.05).mean(),
                avg_relative=g.relative.mean(),avg_return=g.ret.mean()))
        for dt,g in a.groupby('date'):
            t=db[m,dt[:7]];d=day.get_loc(dt);p=bydate[m,dt]
            assert list(p.ticker)==list(t.ix) and (p.ok.values==t.ok[:t.n]).all()
            assert np.array_equal(t.window,raw['close'][:d][-64:,names.get_indexer(t.names)],equal_nan=True)
            model=coefs.loc[m,quarter(dt)]
            mu=model[['mean_'+k for k in F]].values.astype(float)
            sd=model[['sd_'+k for k in F]].values.astype(float)
            x=np.clip((t.fx-mu)/sd,-5,5)
            value=expit(model.intercept+x@model[F].values.astype(float))
            xvol=expit(model.v0+x[:,0]*model.v1)
            err=np.nanmax(abs(value[:t.n]-p.full.values))
            assert err<1e-12 and np.nanmax(abs(xvol[:t.n]-p.vol.values))<1e-12
            g=g.sort_values('slot')
            assert np.allclose(value[t.slots],g.full,equal_nan=True)
            assert np.allclose(xvol[t.slots],g.vol,equal_nan=True)
            for k,v in [('full',value),('vol',xvol)]:
                limit=max(.25,np.nanpercentile(v[:t.n],90)) if np.isfinite(v[:t.n]).sum()>=20 else np.inf
                actual=g[k+'_chosen'].to_numpy()
                expected=np.zeros(2,dtype=bool);h=np.where(np.isfinite(v[t.slots]),v[t.slots],-np.inf)
                if h.max()>=limit:expected[h.argmax()]=True
                assert np.array_equal(expected,actual)
            if t.fit:
                assert np.allclose(t.held-np.median(t.y[t.V]),g.relative,equal_nan=True)
            logs.append(dict(market=m,date=dt,n=len(p),recomputed=err,eligible=t.fit,
                        valid=g.scored.sum(),end=t.end,native=t.native,cut=quarter(dt),last=model['last']))
    write(logs,'reconciliation');write(summ,'direction')
def by_account(m):
    if m=='EU':
        from eu_clock import install
        install()
    p=read('results').query('market==@m and full_chosen').copy()
    ac=read('accounts').query('market==@m and rule=="full" and scenario=="base" and mode=="C"')
    base=ac[ac.omit.isna()].iloc[0]
    orders=unpack('orders_'+m)
    moves=read('alerts').query('market==@m and rule=="full"').set_index('date')
    nav=unpack('nav_'+m).set_index('date')
    for s in read('accounts').query('market==@m and omit.isna()').itertuples():
        v=nav.loc[s.start:,s.key]
        trades=orders[(orders.date>=s.start)&(orders.key==s.key)]
        fee=1+(.003 if s.scenario in ('cost','joint') else .0015)*trades.notional.abs()
        assert len(trades)==s.orders and abs(fee.sum()-s.fees)<1e-7
        assert np.allclose(trades.fee,fee,atol=1e-8,rtol=0.)
        assert abs((v.iat[-1]/v.iat[0])**(1/s.years)-1-s.cagr)<1.e-10
        assert abs(min(v/v.cummax()-1)-s.maxdd)<1.e-12
    e=read('effects').query('market==@m').iloc[0]
    assert abs(e.no_stop+e.stop_increment+e.reentry_increment-e.native)<1e-10
    root=c.src.R;acts=[];tests=[]
    with tempfile.TemporaryDirectory() as work:
        tmp=Path(work)
        for k in ('plans','project','macro.csv','inputs'):(tmp/k).symlink_to(root/k)
        (tmp/'corrette').mkdir()
        np.savez(tmp/'corrette'/f'{m}.npz',**z.carica(m))
        c.src.R=tmp
        pk,anchor=c.controls(m)[0]['UNICA']
        def reconstruct(exclude):
            tape=anchor.copy()
            for r in p.itertuples():
                if r.date in exclude:continue
                k=pk.days.get_loc(r.date)
                j=list(pk.q['tickers']).index(r.ticker)
                dates=pk.days[(pk.days>pd.Timestamp(r.date))&pk.q['events']]
                stop=pk.days.get_loc(dates[0]) if len(dates) else len(tape)
                assert moves.loc[r.date,'days']==stop-k
                tape[k:stop,j]*=.5
                tape[k:stop,-2]+=anchor[k:stop,j]-tape[k:stop,j]
            return c.run_native(pk,tape,'base')
        def metrics(out):return c.summary(out['nav'].loc[c.START:])
        main=reconstruct([])
        assert max(abs(main['nav'].values-nav.full_base_C.values))<1.e-7
        ref=metrics(reconstruct(p.date.tolist()))
        assert abs(ref['cagr']-base.cagr+base.delta_pp/100)<1e-10
        popular='' if p.empty else p.ticker.value_counts().sort_index().idxmax()
        for label,excluded in [('unscored',p.loc[~p.scored,'date'].tolist()),('most_alerted',p.loc[p.ticker==popular,'date'].tolist())]:
            out=reconstruct(excluded);stats=metrics(out)
            tests.append(dict(market=m,exclusion=label,ticker=popular if label=='most_alerted' else '',
                n_removed=len(excluded),n_kept=len(p)-len(excluded),cagr=stats['cagr'],dd=stats['maxdd'],delta_pp=100*(stats['cagr']-ref['cagr'])))
        for r in p.itertuples():
            row=moves.loc[r.date];omit=reconstruct([r.date])
            old=ac[ac.omit==r.date].iloc[0]
            assert abs(metrics(omit)['cagr']-old.cagr)<1.e-10
            def during(obj):
                v=obj['fills'];return v[(v.date>=pd.Timestamp(r.date))&(v.date<pd.Timestamp(row.next_plan if pd.notna(row.next_plan) else base.end))].reset_index(drop=True)
            with_alert=during(main);without=during(omit)
            changed=not with_alert[c.FILLS[:-2]].equals(without[c.FILLS[:-2]]) or not np.allclose(with_alert.notional,without.notional,atol=1.e-7,rtol=0)
            acts.append(dict(market=m,date=r.date,ticker=r.ticker,days=row.days,scored=r.scored,prob=r.full,
                gap=r.relative,weight=r.target,orders=len(with_alert),others=len(without),changed=changed,
                stops=with_alert.kind.eq('STOP').sum(),without_pp=old.delta_pp,impact_pp=base.delta_pp-old.delta_pp))
        c.src.R=root
    return acts,tests
if __name__=='__main__':
    event_audit()
    with ProcessPoolExecutor(3) as worker:r=list(worker.map(by_account,M))
    write(sum([x[0] for x in r],[]),'episodes')
    write(sum([x[1] for x in r],[]),'exclusions')
    print(read('exclusions').round(5).to_string(index=False))
    print(read('direction').round(4).to_string(index=False))
