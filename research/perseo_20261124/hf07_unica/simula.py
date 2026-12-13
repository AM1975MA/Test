"""Full, independent, self-financing UNICA accounts and isolated omissions (C01)."""
from piani import *
from collections import defaultdict

def plans(m):
    return pd.read_csv(OUT/'piani.csv',parse_dates=['date','end'],float_precision='round_trip').query('market==@m').reset_index(drop=True)

def adjust(pk,u,df,arm):
    days=pk.days
    ia,ib=pk.q['d1'][0],pk.q['d2'][0]
    t=u.copy()
    for r in df.itertuples():
        wa=getattr(r,arm)
        if abs(wa-r.UNICA)<=EPS:continue
        i,j=days.get_loc(r.date),days.get_loc(r.end)
        assert r.eligible and (ia[i:j]==ia[i]).all() and (ib[i:j]==ib[i]).all()
        assert .25-EPS<=wa<=.75+EPS and (wa-.5)*(r.UNICA-.5)>=-EPS
        a,b=ia[i],ib[i]
        mask=(u[i:j,a]>1.e-10)&(u[i:j,b]>1.e-10)
        k=np.arange(i,j)[mask]
        total=u[k,a]+u[k,b]
        assert len(k)>0 and k[0]==i
        np.testing.assert_allclose(u[k,a]/total,r.UNICA,atol=EPS,rtol=0.)
        t[k,a]=wa*total
        t[k,b]=(1-wa)*total
    assert np.array_equal(t>0,u>0) and np.array_equal(t[:,-2:],u[:,-2:])
    np.testing.assert_allclose(t.sum(1),u.sum(1),atol=EPS,rtol=0.)
    return t

def run(m):
    p=plans(m)
    ctrl=c.controls(m)
    h=c.History(ctrl,pd.DataFrame(),trail=False)
    pk,u=ctrl[0]['UNICA']
    v=pd.read_pickle(TMP/f'base_{m}_nav.pkl')
    f=pd.read_pickle(TMP/f'base_{m}_eseguiti.pkl')
    records=defaultdict(list)
    for k in ['metriche','nav','eseguiti','posizioni','riconciliazione','mesi']:
        records[k].append(pd.read_pickle(TMP/f'base_{m}_{k}.pkl'))
    check=[];omit=[];sensitivity=[];events=[]
    assert np.array_equal(adjust(pk,u,p,'UNICA'),u)
    for sc in c.CASES:
        ref=v.query('arm=="UNICA" and scenario==@sc').set_index('date').nav
        trades=f.query('arm=="UNICA" and scenario==@sc')
        raw=c.run_native(pk,u,sc)
        ef,en=exposure.check_delta(raw,ref,trades)
        check.append(dict(market=m,arm='UNICA',scenario=sc,cut=pd.NaT,nav=en,orders=ef))
    base=v.query('arm=="UNICA" and scenario=="base"').set_index('date').nav
    baseline=c.summary(base.loc[B:])
    for arm in ALL:
        t=adjust(pk,u,p,arm)
        changed=p[abs(p[arm]-p.UNICA)>EPS]
        for sc in c.CASES:
            result=c.run_native(pk,t,sc)
            ledger=c.ledger(m,arm,sc,result,h)
            for k,frame in ledger.items():records[k].append(frame)
            if sc!='base':continue
            nav=result['nav']
            state=c.summary(nav.loc[B:])
            assert max(abs(nav.loc[:changed.date.min()]-base.loc[:changed.date.min()]))<1.e-7
            if arm not in MAIN:continue
            dates=sorted(set(list(p.groupby(p.date.dt.year).date.min())+[pd.Timestamp('2024-06-14'),pd.Timestamp('2025-06-30')]))
            for cut in dates:
                altered=p.copy()
                altered.loc[p.date>cut,arm]=p.loc[p.date>cut,'UNICA']
                temp=adjust(pk,u,altered,arm)
                assert np.array_equal(temp[pk.days<=cut],t[pk.days<=cut])
                q=c.run_native(pk,temp,sc)
                prior=result['fills'][result['fills'].date<=cut].reset_index(drop=True)
                cand=q['fills'][q['fills'].date<=cut].reset_index(drop=True)
                pd.testing.assert_frame_equal(prior,cand,check_exact=True)
                en=abs(q['nav']-nav).loc[:cut].max()
                assert en<1.e-7
                check.append(dict(market=m,arm=arm,scenario=sc,cut=cut,nav=en,orders=0.))
            for r in changed.itertuples():
                start=pk.days.get_loc(r.date);stop=pk.days.get_loc(r.end)
                temp=t.copy()
                temp[start:stop]=u[start:stop]
                trial=c.run_native(pk,temp,sc)
                curve=trial['nav']
                err=max(abs(curve.loc[:r.date]-nav.loc[:r.date]))
                assert err<1.e-7
                px=pd.DataFrame(trial['q']['O'],index=pk.days,columns=trial['q']['tickers'])
                cash=c.reconcile(px,trial['fills'],c.CASES[sc][0])
                rec=max(abs(curve.values-cash['nav']))
                assert rec<1.e-7
                a=c.summary(curve.loc[B:])
                fills=result['fills']
                omit.append(dict(market=m,arm=arm,date=r.date,end=r.end,UNICA=r.UNICA,weight=getattr(r,arm),
                   weight_move=abs(getattr(r,arm)-r.UNICA),stronger=abs(getattr(r,arm)-.5)>abs(r.UNICA-.5),
                   cagr=state['cagr'],without=a['cagr'],delta_without=a['cagr']-baseline['cagr'],
                   contribution=state['cagr']-a['cagr'],maxdd_without=a['maxdd'],prefix=err,reconcile=rec,
                   log_at_end=np.log(nav.at[r.end]/curve.at[r.end]),log_final=np.log(nav.iloc[-1]/curve.iloc[-1]),
                   trades=int(fills.date.eq(r.date).sum()),blocked=bool(result['book']['ledger'][start,11])))
        print(m,arm,len(changed),flush=True)
    # Q2 D2 reconstructed opens. Frozen signals, native controls and defences.
    exposure.OUT=TMP.resolve()
    d2,info=exposure.environment(m)
    def oracle(kind):
        a=pd.read_csv(Q/'prova/out'/f'e_oracolo_{kind}.csv.gz',float_precision='round_trip',parse_dates=['date'])
        return a[a.market==m]
    refnav=oracle('nav')
    reftr=oracle('ordini')
    for arm in ['UNICA','F7']+ALL:
        spec,t=d2[arm if arm=='F7' else 'UNICA']
        assert pk.days.equals(spec.days) and pk.plans.index.equals(spec.plans.index)
        if arm in ALL:
            np.testing.assert_allclose(t,u,atol=EPS,rtol=0.)
            t=adjust(spec,t,p,arm)
        for sc in c.CASES:
            r=c.run_native(spec,t,sc)
            if arm=='UNICA':
                ef,en=exposure.check_delta(r,refnav[refnav.scenario==sc].set_index('date').nav,reftr[reftr.scenario==sc])
                check.append(dict(market=m,arm='UNICA_D2',scenario=sc,cut=pd.NaT,nav=en,orders=ef))
            data=c.ledger(m,arm,sc,r,info)
            for k in ['metriche','riconciliazione','nav','eseguiti','mesi']:records['D2_'+k].append(data[k])
    data={k:pd.concat(parts,ignore_index=True) for k,parts in records.items()}
    for version in ('','D2_'):
        n=data.pop(version+'nav')
        f=c.check_sessions(data.pop(version+'eseguiti'))
        assert not (f.date_unknown|f.off_session).any()
        assert len(n)==len(pk.days)*8*4
        checks=f.groupby(KEY).agg(n=('date','size'),unknown=('date_unknown','sum'),off=('off_session','sum'),
                   volume_flags=('volume_flag','sum'),missing_low=('low_absent','sum'),low_above=('low_above_open','sum'))
        data[version+'sedute']=checks.reset_index()
        p0=data.pop('posizioni') if not version else None
        ids={v:j for j,v in enumerate(pk.q['tickers'])}
        for frame,cols in [(n,['a','b']),(f,['ticker'])]+([(p0,['ticker'])] if p0 is not None else []):
            for col in cols:
                frame[col]=frame[col].map(ids)
                assert not frame[col].isna().any()
        if p0 is not None:save(p0[KEY+['date','ticker','observed']],f'posizioni_{m}',True)
        save(n[KEY+['date','nav','cash_after','A','B','multiplier','rebalance','stops','exposure_after',
            'blocked','n_held','stale_open']].round(6),version+'nav_'+m,True)
        save(f[KEY+['date','ticker','kind','notional','fee','volume_flag','low_absent','low_above_open']].round(6),
             version+'eseguiti_'+m,True)
        stats=[]
        for key,g in n.groupby(KEY):
            for label,start in [('main',B),('since_2023',pd.Timestamp('2023-01-01')),('full',pk.days[0])]:
                serie=g[g.date>=start].set_index('date').nav
                y=(serie.index[-1]-serie.index[0]).days/365.2425
                d=np.diff(np.log(serie))
                stats.append(dict(zip(KEY,key),period=label,vol=np.std(d,ddof=1)*np.sqrt(len(d)/y),
                      downside=np.sqrt((np.minimum(d,0)**2).sum()/y),worst_day=np.expm1(d.min())))
        met=data[version+'metriche'].merge(pd.DataFrame(stats),on=KEY+['period'],validate='1:1')
        counts={a:np.count_nonzero(abs(p[a]-p.UNICA)>EPS) for a in ALL}
        met['target_changes_2022_26']=met.arm.map(counts)
        data[version+'metriche']=met.drop(columns=['changes','diverged'])
        data[version+'mesi']=data[version+'mesi'].drop(columns=['intervention','decision'])
    data.update(omissioni=pd.DataFrame(omit),prefissi=pd.DataFrame(check))
    return data

if __name__=='__main__':
    with ProcessPoolExecutor(3) as pool: markets=list(pool.map(run,M))
    for k in markets[0]:
        g=pd.concat([d[k] for d in markets],ignore_index=True)
        save(g,k,k.endswith('mesi'))
    print('Simulation complete',flush=True)
