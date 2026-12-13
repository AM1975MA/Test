"""HF05. Native UNICA simulations with frozen value-based weight decisions."""
from pathlib import Path
from time import perf_counter
import sys
import numpy as np
import pandas as pd

PREV=Path('../hf_margine')
sys.path.insert(0,str(PREV.resolve()))
import conto04 as prev
from conto04 import h,bind,B,M,CASES,KEY,OUT,c,t3,common_bands,GROUP,export

ARMS=['pari_prob','pari_hist','pari_base','pari_direct','pari_vol','pari_mix']
PAIRS=[('pari_base','pari_prob'),('pari_direct','pari_base'),('pari_vol','pari_direct'),
       ('pari_mix','pari_vol'),('pari_mix','pari_prob')]
TOTO={'pari_mix':'pari_vol'}

def load_signals():
    s=bind(h.load_signals,ARMS=ARMS)(OUT/'segnali.csv')
    assert not s.loc[s.date.lt(h.JUL),ARMS].any().any()
    old=pd.read_csv(PREV/'results/segnali.csv',parse_dates=['date']).set_index(GROUP).sort_index()
    assert s.set_index(GROUP).pari_prob.equals(old.pari_vol)
    return s

class Run(h.Run):
    evaluate=bind(h.Run.evaluate,ARMS=ARMS)
    marginal=bind(prev.Run.marginal,NETWORK=list(TOTO),MATCH=TOTO)

    def parity(self):
        rows=[]
        for sc in CASES:
            nav=self.native[self.native.scenario.eq(sc)].set_index('date')
            tr=self.trades[self.trades.scenario.eq(sc)]
            for mode,signal in [('all_off',self.v.pari_prob&False),('invalid_only',~self.valid)]:
                trial=self.simulate('pari_prob',sc,signal)
                ef,en=h.exposure.check_delta(trial,nav.nav,tr)
                rows.append(dict(market=self.m,scenario=sc,mode=mode,nav_error=en,fill_error=ef))
        return rows

def worker(job):
    m,s,group=job
    r=Run(m,s)
    data=r.evaluate(group)
    data['marginal']=r.marginal(0) if group==0 else pd.DataFrame()
    return data

paths=bind(prev.paths,worker=worker)
check_network=bind(prev.check_network,NETWORK=list(TOTO),MATCH=TOTO)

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
            for ref in controls+[b for a,b in PAIRS if a==arm]:
                def gap(col='cagr',case='base',period='main'):
                    d=frame.at[(m,arm,case,period),col]-frame.at[(m,ref,case,period),col]
                    return d if abs(d)>1e-12 else 0.
                y=g[m,arm]-g[m,ref]
                y=y.mask(y.abs()<1e-12,0.)
                shifts[m,arm,ref]=12*y
                delta=flag[m,arm]^flag[m,ref]
                discord=mask[m,arm]^mask[m,ref]
                # F7 can differ from UNICA even if the overlay never intervenes.
                if not discord.any() and ref!='F7':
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
            incremental=r.at[TOTO[arm],'delta']>0 if arm in TOTO else True
            tests.append(dict(market=m,arm=arm,**crit,inference=infer,
                              positive_vs_matched=incremental if arm in TOTO else None,
                              pass_market=all(crit.values()) and infer and incremental))
    tests=pd.DataFrame(tests)
    tests['pass_all']=tests.groupby('arm').pass_market.transform('all')
    return table,bands,tests

def verify_previous(folder):
    """Match archived HF04 F7, UNICA and fixed probability decisions in four scenarios."""
    rows=[]
    for m in M:
        for suffix in ['nav','eseguiti','posizioni','mesi','metriche']:
            name=f'conto_{suffix}_{m}.csv.xz' if suffix in ('nav','eseguiti','posizioni') else (
                 'conto_mesi.csv.xz' if suffix=='mesi' else 'conto_metriche.csv')
            new=pd.read_csv(folder/name,float_precision='round_trip')
            old=pd.read_csv(PREV/'results'/name,float_precision='round_trip')
            for arm,ref in [('UNICA','UNICA'),('F7','F7'),('pari_prob','pari_vol')]:
                def subset(d,a):
                    g=d[d.market.eq(m)&d.arm.eq(a)].drop(columns='arm').reset_index(drop=True)
                    assert set(g.scenario)==set(CASES)
                    return g
                x,y=subset(new,arm),subset(old,ref)
                pd.testing.assert_frame_equal(x,y,check_exact=True)
                rows.append(dict(market=m,table=suffix,arm=arm,ref=ref,n=len(x),identical=True))
    export('replica_HF04',pd.DataFrame(rows),folder)

class Matches:
    """HF03 export interface. HF05 compares pari_mix against two distinct controls."""
    def items(self):
        return PAIRS
    def __iter__(self):
        return iter(a for a,b in PAIRS)

def finalize(data,folder=OUT):
    bind(h.finalize,MATCH=Matches(),analyze=analyze,export=export)(data,folder)
    verify_previous(folder)
    check_network(folder)
    fields=['market','arm','ref','date','prior','new','eligible','base','mixed','delta',
            'isolated','last','delta_without','vs_unica_without','prefix_error','reconcile_error']
    dif=data['marginal'].reindex(columns=fields)
    table=pd.read_csv(folder/'conto_confronti.csv')
    matched=table[table.arm.eq('pari_mix')&table.ref.eq('pari_vol')]
    assert len(matched)==3 and len(dif)==matched.signals_differ.sum()
    for r in matched.itertuples():
        events=dif[(dif.market==r.market)&(dif.arm==r.arm)]
        assert len(events)==r.signals_differ
        if len(events):
            assert (abs(events.delta-r.delta)<1.e-12).all()
            assert events.eligible.sum()==r.targets_differ
            assert events.new.sum()==r.only_method and events.prior.sum()==r.only_ref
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
