"""HF04. Frozen pair signals, replayed against native UNICA and F7 controls."""
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from time import perf_counter
from types import FunctionType
import sys
import numpy as np
import pandas as pd

PREV=Path('../hf_affidabilita')
sys.path.insert(0,str(PREV.resolve()))
import conto03 as h
from conto03 import B,M,CASES,KEY,OUT,c,t3,common_bands

ARMS=['pari_old','pari_raw','pari_vol','pari_mix','pari_vvol','pari_vmix']
MATCH={'pari_raw':'pari_old','pari_vol':'pari_raw','pari_mix':'pari_vol',
       'pari_vvol':'pari_old','pari_vmix':'pari_vvol'}
NETWORK=['pari_mix','pari_vmix']
GROUP=['market','date']

def bind(f,**changes):
    """Reuse the frozen HF03 simulation code with a private mapping of arms."""
    return FunctionType(f.__code__,dict(f.__globals__,**changes),f.__name__,f.__defaults__,f.__closure__)

def load_signals():
    s=bind(h.load_signals,ARMS=ARMS)(OUT/'segnali.csv')
    assert not s.loc[s.date.lt(h.JUL),ARMS].any().any()
    assert s.pari_vvol.equals(s.pari_old&s.pari_vol)
    assert s.pari_vmix.equals(s.pari_old&s.pari_mix)
    old=pd.read_csv(PREV/'results/segnali.csv',parse_dates=['date']).set_index(GROUP).sort_index()
    assert s.set_index(GROUP).pari_old.equals(old.pari_price)
    return s

class Run(h.Run):
    evaluate=bind(h.Run.evaluate,ARMS=ARMS)

    def parity(self):
        rows=[]
        for sc in CASES:
            nav=self.native[self.native.scenario.eq(sc)].set_index('date')
            tr=self.trades[self.trades.scenario.eq(sc)]
            # With no trigger and with no two-leg plan the reference must be unchanged.
            for arm,signal in [('all_off',self.v.pari_old&False),('invalid_only',~self.valid)]:
                trial=self.simulate('pari_old',sc,signal)
                ef,en=h.exposure.check_delta(trial,nav.nav,tr)
                rows.append(dict(market=self.m,scenario=sc,mode=arm,nav_error=en,fill_error=ef))
        return rows

    def marginal(self,group):
        """One differing decision at a time, both from V and from M, including vetoes."""
        arm=NETWORK[group]
        ref=MATCH[arm]
        prior,new=self.v[ref],self.v[arm]
        dates=self.v.index[prior!=new]
        if not len(dates):
            return pd.DataFrame()
        def run(flags):
            out=self.simulate(arm,'base',flags)
            v=out['nav']
            px=pd.DataFrame(out['q']['O'],index=v.index,columns=out['q']['tickers'])
            cash=c.reconcile(px,out['fills'],15)
            err=np.max(abs(cash['nav']-v.to_numpy()))
            assert err<1.e-7
            return v,c.summary(v.loc[B:])['cagr'],err
        before,base,_=run(prior)
        after,mixed,_=run(new)
        rows=[]
        for date in dates:
            one,back=prior.copy(),new.copy()
            one.at[date],back.at[date]=new.at[date],prior.at[date]
            v,x,fx=run(one)
            w,y,fy=run(back)
            error=max((v-before).loc[:date].abs().max(),(w-after).loc[:date].abs().max())
            assert error<1.e-7
            rows.append(dict(market=self.m,arm=arm,ref=ref,date=date,prior=prior.at[date],
                new=new.at[date],eligible=self.valid.at[date],base=base,mixed=mixed,delta=mixed-base,
                isolated=x-base,last=mixed-y,delta_without=y-base,vs_unica_without=y-self.initial,
                prefix_error=error,reconcile_error=max(fx,fy)))
        return pd.DataFrame(rows)

def worker(job):
    m,s,group=job
    r=Run(m,s)
    data=r.evaluate(group)
    data['marginal']=r.marginal(group)
    return data

def paths(signals):
    with ProcessPoolExecutor(max_workers=6) as pool:
        parts=list(pool.map(worker,[(m,signals,i) for m in M for i in [0,1]]))
    return {k:pd.concat([a[k] for a in parts],ignore_index=True) for k in parts[0]}

def analyze(data,metrics):
    frame=metrics.set_index(KEY+['period'])
    controls=['UNICA','F7']
    comparisons=[]
    shifts={}
    ms=data['mesi']
    g=ms[ms.scenario.eq('base')].pivot(index='month',columns=['market','arm'],values='log')
    assert list(g.index)==list(pd.period_range('2022-01','2026-10',freq='M').astype(str))
    audit=data['signals'].copy()
    audit['month']=audit.date.dt.strftime('%Y-%m')
    flag=audit.pivot(index='month',columns=['market','arm'],values='alarm').reindex(g.index)
    mask=audit.pivot(index='month',columns=['market','arm'],values='target_changed').reindex(g.index)
    assert not mask.isna().any().any()
    for m in M:
        for ref in controls:
            flag[m,ref]=False
            mask[m,ref]=False
        for arm in ARMS:
            for ref in controls+([MATCH[arm]] if arm in MATCH else []):
                def gap(col='cagr',case='base',period='main'):
                    d=frame.at[(m,arm,case,period),col]-frame.at[(m,ref,case,period),col]
                    return d if abs(d)>1e-12 else 0.
                y=g[m,arm]-g[m,ref]
                y=y.mask(y.abs()<1e-12,0.)
                shifts[m,arm,ref]=12*y
                delta=flag[m,arm]^flag[m,ref]
                discord=mask[m,arm]^mask[m,ref]
                if not discord.any():
                    assert y.abs().max()<1.e-10
                om=data['omissions']
                w=om[(om.market==m)&(om.arm==arm)]
                x=frame.loc[(m,arm,'base','main')]
                assert len(w)==x.alarms and int(w.eligible.sum())==x.targets
                omit=w.cagr-frame.at[(m,ref,'base','main'),'cagr']
                min_omit=omit.min() if len(w) else gap()
                comparisons.append(dict(market=m,arm=arm,ref=ref,cagr=x.cagr,maxdd=x.maxdd,
                    alarms=int(x.alarms),targets=int(x.targets),signals_differ=int(delta.sum()),
                    targets_differ=int(discord.sum()),only_method=int((discord&mask[m,arm]).sum()),
                    only_ref=int((discord&mask[m,ref]).sum()),log_discordant_months=y[discord].sum(),
                    log_rest=y[~discord].sum(),delta=gap(),delta_dd=gap('maxdd'),delta_turnover=gap('annual_turnover'),
                    delta_orders=gap('orders'),delta_fees=gap('fees'),delta_stops=gap('stops'),delta_exposure=gap('avg_exposure'),
                    delta_cost=gap(case='cost'),delta_lag=gap(case='lag'),delta_joint=gap(case='joint'),
                    min_stress=min(gap(case=s) for s in CASES[1:]),min_dd=min(gap('maxdd',case=s) for s in CASES),
                    delta_full=gap(period='full'),delta_active=gap(period='active'),delta_2023=gap(period='since_2023'),
                    total_log=y.sum(),log_no_best=y.sum()-y.max(),log_no3=t3.residuo(y),
                    best3='|'.join(y.nlargest(3).index),omissions=len(w),min_omission=min_omit,
                    critical_date=w.loc[omit.idxmin(),'date'] if len(w) else pd.NaT))
    matrix=pd.DataFrame(shifts)
    matrix.columns.names=['market','arm','ref']
    assert matrix.shape==(58,51) and np.isfinite(matrix.to_numpy()).all()
    bands=[]
    for label,start in [('main','2022-01'),('active','2022-07'),('since_2023','2023-01')]:
        for block in h.stats.BLOCCHI:
            bands.append(common_bands(matrix.loc[start:],block).reset_index().assign(period=label))
    bands=pd.concat(bands,ignore_index=True)
    table=pd.DataFrame(comparisons)
    selected=bands[(bands.period=='main')&(bands.block==6)]
    table=table.merge(selected,on=['market','arm','ref'],validate='1:1')
    np.testing.assert_allclose(table.estimate,12*table.total_log/table.n,atol=1.e-12)
    tests=[]
    for arm in ARMS:
        b=selected[selected.arm.eq(arm)&selected.ref.isin(controls)]
        infer=t3.ammissione(b)
        for m in M:
            r=table[(table.market==m)&(table.arm==arm)].set_index('ref')
            x=r.loc['UNICA']
            crit=t3.criteri(x.delta,r.at['F7','delta'],x.min_stress,x.min_dd,x.log_no3,x.delta_2023,x.min_omission)
            incremental=r.at[MATCH[arm],'delta']>0 if arm in NETWORK else True
            tests.append(dict(market=m,arm=arm,**crit,inference=infer,
                              positive_vs_matched=incremental if arm in NETWORK else None,
                              pass_market=all(crit.values()) and infer and incremental))
    tests=pd.DataFrame(tests)
    tests['pass_all']=tests.groupby('arm').pass_market.transform('all')
    return table,bands,tests

def export(name,table,folder,compact=False):
    if name=='disaccordi':
        # The five registered pairwise contrasts include three comparisons without Toto.
        table=table.rename(columns=lambda x:x.replace('_toto','_method'))
    h.export(name,table,folder,compact)

def verify_previous(folder):
    """Require exact equality to the archived rounded HF03 paths and orders."""
    rows=[]
    for m in M:
        for suffix in ['nav','eseguiti','posizioni']:
            name=f'conto_{suffix}_{m}.csv.xz'
            new=pd.read_csv(folder/name).replace({'arm':{'pari_old':'pari_price'}})
            old=pd.read_csv(PREV/'results'/name)
            for a in ['UNICA','F7','pari_price']:
                x=new[new.arm.eq(a)].reset_index(drop=True)
                y=old[old.arm.eq(a)].reset_index(drop=True)
                assert len(x)>0
                pd.testing.assert_frame_equal(x,y,check_exact=True)
                rows.append(dict(market=m,table=suffix,arm=a,n=len(x),identical=True))
    export('replica_HF03',pd.DataFrame(rows),folder)


def check_network(folder):
    # Compare every daily path and every fill as published, and unrounded monthly logs.
    counts=pd.read_csv(folder/'conto_confronti.csv').set_index(['market','arm','ref'])
    logs=pd.read_csv(folder/'conto_mesi.csv.xz',float_precision='round_trip')
    rows=[]
    for m in M:
        tables={name:pd.read_csv(folder/f'conto_{name}_{m}.csv.xz',float_precision='round_trip')
                for name in ['nav','eseguiti','posizioni']}
        tables['mesi']=logs.loc[logs.market.eq(m)]
        for arm in NETWORK:
            ref=MATCH[arm]
            n=counts.at[(m,arm,ref),'signals_differ']
            for scenario in CASES:
                rec=dict(market=m,arm=arm,ref=ref,scenario=scenario,signal_changes=n)
                for name,d in tables.items():
                    def subset(a):
                        return d.loc[d.arm.eq(a)&d.scenario.eq(scenario)].drop(columns='arm').reset_index(drop=True)
                    x,y=subset(arm),subset(ref)
                    assert len(x)>0
                    rec[name+'_rows']=len(x)
                    rec[name+'_equal']=x.equals(y)
                    if n==0:
                        assert rec[name+'_equal'],(m,arm,scenario,name)
                    if name=='nav':
                        rec['max_nav_delta']=abs(x.nav-y.nav).max()
                rows.append(rec)
    export('parita_rete',pd.DataFrame(rows),folder)

def finalize(data,folder=OUT):
    bind(h.finalize,MATCH=MATCH,analyze=analyze,export=export)(data,folder)
    verify_previous(folder)
    check_network(folder)
    fields=['market','arm','ref','date','prior','new','eligible','base','mixed','delta',
            'isolated','last','delta_without','vs_unica_without','prefix_error','reconcile_error']
    dif=data['marginal'].reindex(columns=fields)
    table=pd.read_csv(folder/'conto_confronti.csv')
    matched=table[table.arm.isin(NETWORK)&table.ref.isin(MATCH.values())]
    assert len(matched)==6 and len(dif)==matched.signals_differ.sum()
    for r in matched.itertuples():
        events=dif[(dif.market==r.market)&(dif.arm==r.arm)]
        assert len(events)==r.signals_differ
        if len(events):
            assert (abs(events.delta-r.delta)<1.e-12).all()
            assert events.eligible.sum()==r.targets_differ
            if len(events)==1:
                assert events.delta_without.abs().max()<1.e-12
            assert np.allclose(events.delta_without+events['last'],r.delta,atol=1.e-12,rtol=0.)
    export('marginali',dif,folder)

if __name__=='__main__':
    start=perf_counter()
    signals=load_signals()
    data=paths(signals)
    finalize(data)
    print('Elapsed seconds',round(perf_counter()-start,1),flush=True)
