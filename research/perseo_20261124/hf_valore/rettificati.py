"""HF05C. Hold signals fixed and change price and availability inputs in temporary copies."""
from valore import *
from setup_data import Q
from conto03 import c, exposure
from concurrent.futures import ProcessPoolExecutor
OUT=Path('results')
DATE=pd.Timestamp('2023-11-02')
PATHS=['F7','UNICA','pari_vol','pari_mix']
VERS=['original','D2','prudente']

def csv(path,**kw):
    return pd.read_csv(path,float_precision='round_trip',**kw)

def worker(m):
    exposure.OUT=Path('tmp').resolve()
    signals=csv(OUT/'segnali.csv',parse_dates=['date']).query('market==@m').set_index('date')
    native=c.controls(m)[0]
    pk0,t0=native['UNICA']
    def archived(name,m=m):
        return csv(Q/'prova/out'/name,parse_dates=['date']).query('market==@m')
    oracle=archived('e_oracolo_nav.csv.gz')
    trades=archived('e_oracolo_ordini.csv.gz')
    old=csv(OUT/f'conto_nav_{m}.csv.xz',parse_dates=['date'])
    old_fills=csv(OUT/f'conto_eseguiti_{m}.csv.xz',parse_dates=['date'])
    rows,entries,trail,week=[],[],[],[]
    for ver in VERS:
        models=native if ver=='original' else exposure.environment(m,prudente=ver=='prudente')[0]
        pk,base=models['UNICA']
        days=pk.days
        assert days.equals(pk0.days) and pk.plans.index.equals(pk0.plans.index)
        assert np.array_equal(pk.q['tickers'],pk0.q['tickers'])
        i=np.arange(len(days))
        ia,ib=pk.q['d1'][0],pk.q['d2'][0]
        ids=days.get_indexer(signals.index)
        plan=pk.plans.index.to_series().reindex(days,method='ffill')
        assert min(ids)>=0 and np.array_equal(plan.iloc[ids].values,signals.index.values)
        ok=(ia!=ib)&(base[i,ia]>1.e-10)&(base[i,ib]>1.e-10)
        for arm in PATHS+(['isolated','omit'] if m=='TR' else []):
            if arm in ('F7','UNICA'):
                spec,tape=models[arm]
            else:
                spec,tape=pk,base.copy()
                active=signals.pari_vol if arm=='pari_vol' else signals.pari_mix
                if arm=='isolated': active=active&(active.index==DATE)
                if arm=='omit': active=active&(active.index!=DATE)
                z=i[plan.isin(active.index[active&ok[ids]]).to_numpy()&ok]
                tape[z,ia[z]]=tape[z,ib[z]]=(base[z,ia[z]]+base[z,ib[z]])/2
                assert np.array_equal(tape>0,base>0)
                np.testing.assert_allclose(tape.sum(1),base.sum(1),rtol=0,atol=1.e-12)
                if arm=='isolated': assert len(z)>0
            assert spec.days.equals(days)
            for sc in c.CASES:
                if arm not in PATHS and sc!='base':continue
                key=dict(market=m,version=ver,arm=arm,scenario=sc)
                r=c.run_native(spec,tape,sc)
                q=r['q']
                nav=r['nav']
                f=r['fills']
                px=pd.DataFrame(q['O'],index=days,columns=q['tickers'])
                fresh=c.reconcile(px,f,c.CASES[sc][0])
                err=np.abs(fresh['nav']-nav.to_numpy()).max()
                assert max(err,r['engine_error'])<1.e-7
                d=r['book']['ledger']
                held=np.zeros_like(q['observed'],dtype=bool)
                held[1:]=fresh['quantity'][:-1]>1.e-7
                stale=(held&~q['observed']).sum(1)
                daily=pd.DataFrame(dict(**key,date=days,nav=nav.values,rebalance=d[:,3].astype(bool),
                    blocked=d[:,11].astype(bool),stale=stale,orders=f.groupby('date').size().reindex(days,fill_value=0).values,
                    multiplier=d[:,1],event=q['events']))
                if ver=='original':
                    static=0
                    if arm in PATHS:
                        v=old.query('arm==@arm and scenario==@sc').set_index('date').nav
                        t=old_fills.query('arm==@arm and scenario==@sc')
                        assert v.index.equals(days) and np.array_equal(t[['date','kind']].values,f[['date','kind']].values)
                        static=max(abs(nav-v).max(),np.abs(t[['fee','notional']].values-f[['fee','notional']].values).max())
                        assert static<5.1e-7
                else:static=np.nan
                ef=en=np.nan
                if ver=='D2' and arm=='UNICA':
                    ef,en=exposure.check_delta(r,oracle[oracle.scenario==sc].set_index('date').nav,trades[trades.scenario==sc])
                if m=='TR' and sc=='base':
                    week.append(daily[daily.date.between('2023-12-01','2023-12-11')].copy())
                if ver!='original':
                    trail.append(daily.assign(nav=daily.nav.round(6),multiplier=daily.multiplier.round(8)))
                    t=f[['date','ticker','kind','fee','notional']].copy()
                    t.ticker=px.columns.get_indexer(t.ticker)
                    assert t.ticker.ge(0).all()
                    entries.append(t.assign(**key).round(6))
                zf=f[f.date>=B]
                sub=daily[daily.date>=B]
                ref=native[arm if arm in ('F7','UNICA') else 'UNICA'][0]
                rows.append(dict(**key,**c.summary(nav.loc[B:]),orders=len(zf),fees=zf.fee.sum(),
                    blocked=sub.blocked.sum(),stale=sub.stale.sum(),rebalance=sub.rebalance.sum(),
                    calendar_changes=(spec.q['events']!=ref.q['events']).sum(),
                    changed_open_flags=(spec.q['observed']!=ref.q['observed']).sum(),
                    changes_cap=(spec.q['g']!=ref.q['g']).sum(),
                    changed_weights=(abs(base-t0)>1.e-12).any(1).sum(),engine=r['engine_error'],
                    error_nav=err,error_HF05=static if arm in PATHS else np.nan,error_D2_nav=en,error_D2_fills=ef))
    for label,frames in [('nav',trail),('eseguiti',entries)]:
        pd.concat(frames,ignore_index=True).to_csv(OUT/f'C_{label}_{m}.csv.xz',index=False,compression=dict(method='xz',preset=3))
    return pd.DataFrame(rows),pd.concat(week,ignore_index=True) if week else None

def main():
    assert hashlib.sha256((OUT/'segnali.csv').read_bytes()).hexdigest()=='53874ef27fd2225e08467e36f847438dda296e8eee5596ef5248250175f61202'
    with ProcessPoolExecutor(3) as pool:
        out=list(pool.map(worker,M))
    x=pd.concat([z for z,_ in out],ignore_index=True)
    keys=['market','scenario','arm']
    for ver,fil,field in [('original',OUT/'conto_metriche.csv','cagr'),('D2',Q/'prova/out/e_metriche.csv','cagr'),
                          ('prudente',Q/'prova/out/e_sensibilita.csv','cagr_test')]:
        y=csv(fil).query('period=="main"')
        if ver=='prudente':
            assert set(y.market)=={'TR','EU'}
            # Q2 has no extra US edits. The D2 controls are also the prudent US controls.
            us=csv(Q/'prova/out/e_metriche.csv').query('period=="main" and market=="USA"')
            y=pd.concat([y,us.rename(columns={'cagr':'cagr_test'})],ignore_index=True)
        arms=PATHS if ver=='original' else PATHS[:2]
        ref=x.query('version==@ver and arm in @arms').merge(y,on=keys,suffixes=('','_ref'),validate='1:1')
        assert len(ref)==12*len(arms)
        for col in ['cagr','maxdd','final','fees','orders']:
            diff=abs(ref[col]-ref['cagr_test' if col=='cagr' and field!=col else col+'_ref'])
            assert diff.max()<1.e-7,(ver,col,diff.max())
            x.loc[(x.version==ver)&x.arm.isin(arms),'maxerr_'+col]=diff.max()
    by=['market','scenario','version']
    for arm in ['UNICA','pari_vol']:
        ref=x[x.arm==arm].set_index(by)
        for col in ['cagr','maxdd','fees','log']:
            x['delta_'+col+'_'+arm]=x[col]-ref[col].reindex(pd.MultiIndex.from_frame(x[by])).values
    x.to_csv(OUT/'C_conti.csv',index=False)
    week=pd.concat([y for _,y in out if y is not None],ignore_index=True)
    key=['date','version']
    v=week[week.arm=='UNICA'].set_index(key).nav
    week['log_vs_unica']=np.log(week.nav/v.reindex(pd.MultiIndex.from_frame(week[key])).values)
    week.to_csv(OUT/'C_dicembre_TR.csv',index=False)
    print(x.query('scenario=="base" and arm in ["pari_mix","isolated","omit"]').iloc[:,[0,1,2,-8,-4]].to_string(index=False))
if __name__=='__main__':main()
