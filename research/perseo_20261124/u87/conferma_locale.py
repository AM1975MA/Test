"""Controlli mensili della scelta locale e possibilità di anticipare il solo rientro."""
import numpy as np
import pandas as pd

from riserva import HERE, PROJECT, MARKETS, WINDOWS, conti, stats, combine, attribution


def signals(core, benchmark, local, weekly_reentry, delay):
    p = pd.concat([core.rename('core'), benchmark.rename('broad')], axis=1)
    fast, slow = (p.pct_change(n, fill_method=None).shift() for n in (5,20))
    dates = core.index
    weekly = ~dates.to_period('W-SUN').duplicated()
    plan, schedule, log = local.set_index('date'), {}, []
    state = 'piena'
    for i, date in enumerate(dates):
        monthly = date in plan.index
        if i==0 or not (monthly or (weekly[i] and weekly_reentry)):
            continue
        prev = state
        signals_ok = fast.iloc[i].notna().all() and slow.iloc[i].notna().all()
        if monthly:
            row = plan.loc[date]
            for k in ('known', 'local_known'):
                assert pd.isna(row[k]) or row[k] < date
            known_pair = (pd.notna(row.local_known) and row.families_top10>0 and
                          pd.notna(row.a) and pd.notna(row.b) and pd.notna(row.local_a) and pd.notna(row.local_b))
            if not known_pair or row.local_a or row.local_b:
                state = 'piena'
            elif signals_ok:
                reserve = 'indice' if slow.broad.iat[i]>0 else 'cash'
                fast_ref = fast.broad.iat[i] if reserve=='indice' else 0.
                slow_ref = slow.broad.iat[i] if reserve=='indice' else 0.
                weak = slow.core.iat[i] < min(0., slow_ref) and fast.core.iat[i] < fast_ref
                restored = fast.core.iat[i] > max(0., fast_ref)
                if prev=='piena':
                    state = reserve if weak else 'piena'
                else:
                    state = 'piena' if restored else reserve
        elif state != 'piena' and np.isfinite(fast.core.iat[i]):
            fast_ref = fast.broad.iat[i] if state=='indice' else 0.
            if np.isfinite(fast_ref) and fast.core.iat[i]>max(0.,fast_ref):
                state='piena'
        if prev != state and i+delay<len(dates):
            schedule[dates[i+delay]]=(dates[i-1],state)
        log.append((date,dates[i-1],monthly,prev,state))
    return schedule, pd.DataFrame(log,columns=['date','known','monthly','previous','state'])


def run():
    src=PROJECT/'u86/results'
    data=pd.read_csv(src/'BASE_RISERVA.csv.gz',parse_dates=['date'])
    truth=pd.read_csv(src/'BASE_U75.csv.gz',parse_dates=['date'])
    plans=pd.read_csv(PROJECT/'u75/SEGNALI.csv',parse_dates=['date','known','local_known'])
    cycles=pd.read_csv(PROJECT/'u73/confronto_completo/MESI.csv',parse_dates=['start','end']).query("model == 'U44'")
    reports,orders,paths,logs,audits,monthly=[],[],[],[],[],[]
    boundary=pd.Timestamp('2023-06-15')
    for market in MARKETS:
        shadow=data.query('market==@market and bps==15').set_index('date').sort_index()
        choice=plans.query('market==@market and bps==15')
        for bps in (15,30):
            df=data.query('market==@market and bps==@bps').set_index('date').sort_index()
            plan=conti.planned(plans.query('market==@market and bps==@bps'),df.index,'CONFERMA',0)
            case=conti.Scenario('U87',bps,0)
            base=conti.simulate(df.core,df.benchmark,plan,case)
            expected=truth.query('market==@market and bps==@bps').set_index('date').nav.reindex(df.index)
            np.testing.assert_allclose(base.nav,expected,rtol=2e-12)
            for delay in (0,1):
                for method,weekly_reentry in [('conferma_mensile',False),('rientro_settimanale',True)]:
                    tags=dict(market=market,bps=bps,delay=delay,method=method)
                    overlay,log=signals(shadow.core,shadow.benchmark,choice,weekly_reentry,delay)
                    small=shadow.loc[:boundary]
                    prefix,log_short=signals(small.core,small.benchmark,choice[choice.date<=boundary],weekly_reentry,delay)
                    pd.testing.assert_frame_equal(log_short,log.loc[log.date<=boundary].reset_index(drop=True))
                    assert prefix=={d:r for d,r in overlay.items() if d<=boundary}
                    result=conti.simulate(df.core,df.benchmark,combine(plan,overlay),case)
                    partial=conti.simulate(df.core.loc[:boundary],df.benchmark.loc[:boundary],
                                           combine({d:r for d,r in plan.items() if d<=boundary},prefix),case)
                    pd.testing.assert_frame_equal(result.loc[:boundary],partial)
                    audits.append(dict(**tags,n_prefix=len(partial),changes=len(overlay),
                                       enters=int(((log.previous=='piena')&(log.state!='piena')).sum()),
                                       weekly_restores=int((~log.monthly&(log.previous!='piena')&(log.state=='piena')).sum())))
                    deltas=attribution(result,base)
                    trx=result.loc[result.fee.gt(0),['known','turn_u44','turn_benchmark','fee','target','target_benchmark']]
                    orders.append(trx.reset_index().assign(**tags))
                    if bps==15 and delay==0:
                        logs.append(log.assign(**tags))
                        paths.append(result.nav.reset_index().assign(**tags))
                        cm=cycles[cycles.market==market].sort_values('start').copy()
                        for name,nav in [('rule',result.nav),('u75',base.nav)]:
                            cm[name]=np.log(nav.loc[cm.end].to_numpy()/nav.loc[cm.start].to_numpy())
                        monthly.append(cm[['start','end','rule','u75']].assign(**tags))
                    for window,(start,end) in WINDOWS.items():
                        sub=result.loc[start:end];ss=base.loc[sub.index];a=stats(sub.nav);b=stats(ss.nav)
                        reports.append(dict(**tags,window=window,**a,delta_cagr=a['cagr']-b['cagr'],
                                            delta_dd=a['maxdd']-b['maxdd'],**deltas.loc[sub.index[:-1]].sum().to_dict()))
    months=pd.concat(monthly);rng=np.random.default_rng(8701);starts=rng.integers(0,82,(5000,14))
    ix=((starts[:,:,None]+np.arange(6))%82).reshape(5000,-1)[:,:82]
    intervals=[]
    for market,g in months.groupby('market'):
        wide=g.pivot(index='start',columns='method',values='rule').sort_index()
        wide['U75']=g.drop_duplicates('start').set_index('start').u75.reindex(wide.index)
        assert len(wide)==82 and wide.notna().all().all()
        f=365.25/(g.end.max()-g.start.min()).days
        for m,c in [('conferma_mensile','U75'),('rientro_settimanale','U75'),('rientro_settimanale','conferma_mensile')]:
            a,b=wide[m].to_numpy(),wide[c].to_numpy()
            boot=np.exp(a[ix].sum(axis=1)*f)-np.exp(b[ix].sum(axis=1)*f)
            bounds=np.quantile(boot,[.025,.975]);intervals.append(dict(market=market,method=m,control=c,
                cycles=len(wide),delta_cagr=np.exp(a.sum()*f)-np.exp(b.sum()*f),lo95=bounds[0],hi95=bounds[1]))
    for name,rows in [('SINTESI',pd.DataFrame(reports)),('ORDINI',pd.concat(orders)),('NAV',pd.concat(paths)),
                      ('CAMBI',pd.concat(logs).query('previous != state')),('AUDIT',pd.DataFrame(audits)),
                      ('INTERVALLI',pd.DataFrame(intervals))]:
        gz=name in ('NAV','ORDINI');suffix='.csv.gz' if gz else '.csv'
        rows.to_csv(HERE/(name+'_CONFERMA'+suffix),index=False,float_format='%.12g',
                    compression={'method':'gzip','mtime':0} if gz else None)


if __name__=='__main__':
    run()
