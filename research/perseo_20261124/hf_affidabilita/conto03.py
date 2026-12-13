"""HF03 · autonomous trading simulations, frozen signals, no live orders."""
from pathlib import Path
import sys
import types
from concurrent.futures import ProcessPoolExecutor
from time import perf_counter

sys.path.insert(0,str(Path('../hf_mensile').resolve()))
from setup_data import M,Q,B,D,np,pd
from prediction import common_bands
import statistica as stats
import portafoglio as t3
import conto as c
sys.path.insert(0,str(Q/'prova'))
import esposizione as exposure

MATCH={'raw_toto':'raw_vol','mae_toto':'mae_price','pari_toto':'pari_price'}
ARMS=[x for a,b in MATCH.items() for x in (b,a)]
CASES=list(c.CASES)
JUL=pd.Timestamp('2022-07-01')
KEY=['market','arm','scenario']
PERIODS={'full':'2020-01-01','main':'2022-01-01','active':'2022-07-01','since_2023':'2023-01-01'}
OUT=Path('results')

def shifted(days,mask,lag):
    """The target applies from its plan date until overridden, shifted together in lag scenarios."""
    assert len(days)==len(mask) and mask.dtype==bool and lag in (0,1)
    result=np.r_[False,mask[:-1]] if lag else mask.copy()
    result[-1]=False # final valuation only
    return result

# Use Q's verified reduction at the native engine, changing only the duration of a signal.
# Q does not load an alternative price file in this path.
half=types.FunctionType(exposure.replay.__code__,dict(exposure.replay.__globals__,finestre=shifted))

def load_signals(path):
    s=pd.read_csv(path,parse_dates=['date'],usecols=['market','date']+ARMS)
    assert len(s)==174 and not s.duplicated(['market','date']).any()
    assert set(s.market)==set(M) and s.groupby('market').size().eq(58).all()
    assert s[ARMS].isin([0,1]).all().all()
    s[ARMS]=s[ARMS].astype(bool)
    assert not s.loc[s.date.lt(JUL),ARMS[2:]].any().any()
    return s.sort_values(['market','date']).reset_index(drop=True)

class Run:
    def __init__(self,m,s):
        ctrl=c.controls(m)
        self.h=c.History(ctrl,pd.DataFrame(),trail=False)
        self.m=m
        self.pk,self.base=ctrl[0]['UNICA']
        self.v=s[s.market.eq(m)].set_index('date')
        assert set(self.v.index)==self.h.opportunities
        self.days=self.pk.days
        self.idx=self.days.get_indexer(self.v.index)
        self.plan=self.pk.plans.index.to_series().reindex(self.days,method='ffill')
        self.ia,self.ib=self.pk.q['d1'][0],self.pk.q['d2'][0]
        self.i=np.arange(len(self.days))
        self.mass=self.base[self.i,self.ia]+self.base[self.i,self.ib]
        self.pair=((self.ia!=self.ib)&(self.base[self.i,self.ia]>1e-10)&(self.base[self.i,self.ib]>1e-10))
        self.valid=pd.Series(self.pair[self.idx],index=self.v.index)
        self.native=pd.read_pickle('tmp/base_'+m+'_nav.pkl').query('arm=="UNICA"')
        self.trades=pd.read_pickle('tmp/base_'+m+'_eseguiti.pkl').query('arm=="UNICA"')
        self.initial=c.summary(self.native[self.native.scenario.eq('base')].set_index('date').nav.loc[B:])['cagr']
        assert np.all(self.idx>=0) and np.all(self.plan.iloc[self.idx].values==self.v.index.values)
        assert np.all(self.pk.q['events'][self.idx])
        assert self.pk.days[-1]==D

    def simulate(self,arm,scenario,alarm):
        if arm.startswith('pari'):
            alarm=alarm&self.valid
        mask=self.plan.isin(alarm.index[alarm]).to_numpy()
        if arm.startswith('pari'):
            mask &= self.pair
            t=self.base.copy()
            z=self.i[mask]
            t[z,self.ia[mask]]=t[z,self.ib[mask]]=self.mass[mask]/2
            assert np.allclose(t.sum(1),self.base.sum(1),atol=1.e-12,rtol=0.)
            assert np.array_equal(t[:,-2:],self.base[:,-2:]) and np.array_equal(t>0,self.base>0)
            out=c.run_native(self.pk,t,scenario)
            out['action']=shifted(self.days,mask,c.CASES[scenario][1]).astype(int)
        else:
            out=half(self.pk,self.base,scenario,mask)
            assert np.array_equal(out['action'],shifted(self.days,mask,c.CASES[scenario][1]))
        return out

    def parity(self):
        rows=[]
        for sc in CASES:
            nav=self.native[self.native.scenario.eq(sc)].set_index('date')
            tr=self.trades[self.trades.scenario.eq(sc)]
            for arm in ['raw_toto','pari_toto']:
                trial=self.simulate(arm,sc,self.v[arm]&False)
                ef,en=exposure.check_delta(trial,nav.nav,tr)
                rows.append(dict(market=self.m,scenario=sc,mode=arm,nav_error=en,fill_error=ef))
        return rows

    def omissions(self,arm,alarm,out):
        records=[]
        pref=[]
        def check(new,cut):
            v=out['nav'].loc[:cut]
            err=(v-new['nav'].loc[:cut]).abs().max()
            assert err<1e-7
            t=out['fills']; t=t[t.date<cut]
            f=new['fills']; f=f[f.date<cut]
            assert np.array_equal(t[['date','ticker','kind']].values,f[['date','ticker','kind']].values)
            assert np.max(abs(t[['price','fee','notional']].to_numpy()-f[['price','fee','notional']].to_numpy()),initial=0.)<1e-7
            return err
        cuts=[pd.Timestamp('2024-06-14'),pd.Timestamp('2025-06-30'),*self.v.groupby(self.v.index.year).head(1).index]
        for cut in cuts:
            changed=alarm.copy()
            changed.loc[changed.index>cut]=~changed.loc[changed.index>cut]
            result=self.simulate(arm,'base',changed)
            # New signals apply strictly after the cut. Check transactions through the cut.
            after=self.days[self.days>cut][0]
            err=check(result,after)
            pref.append(dict(market=self.m,arm=arm,cut=cut,error=err))
        orig=c.summary(out['nav'].loc[B:])
        for dt in alarm.index[alarm]:
            flags=alarm.copy()
            flags.at[dt]=False
            trial=self.simulate(arm,'base',flags)
            v=trial['nav']
            err=check(trial,dt)
            detail=c.summary(v.loc[B:])
            q=trial['q']
            px=pd.DataFrame(q['O'],index=self.days,columns=q['tickers'])
            cash=c.reconcile(px,trial['fills'],15)
            rec=np.max(np.abs(cash['nav']-v.to_numpy()))
            assert rec<1.e-7
            records.append(dict(market=self.m,arm=arm,date=dt,eligible=bool(self.valid.at[dt] or not arm.startswith('pari')),
                              cagr=detail['cagr'],maxdd=detail['maxdd'],delta_unica=detail['cagr']-self.initial,
                              contribution=orig['cagr']-detail['cagr'],prefix_err=err,reconcile_err=rec))
        return records,pref

    def evaluate(self,group):
        logs=[]; audits=[]; omissions=[]; prefix=[]
        parity=self.parity() if group==0 else []
        print(self.m,'parity OK',flush=True)
        for arm in ARMS[group::2]:
            alarm=self.v[arm]
            active=alarm&self.valid if arm.startswith('pari') else alarm
            assert active.index.equals(self.v.index)
            for sc in CASES:
                r=self.simulate(arm,sc,alarm)
                first=active.index[active].min() if active.any() else D
                ref=self.native[self.native.scenario.eq(sc)].set_index('date').nav
                assert (r['nav'].loc[:first]-ref.loc[:first]).abs().max()<1.e-7
                d=c.ledger(self.m,arm,sc,r,self.h)
                assert d['riconciliazione'].max_nav.max()<1e-7
                logs.append(d)
                if sc=='base':
                    original=r
                    delta=(d['nav'].set_index('date').nav-ref).abs()
                    audit=pd.DataFrame(dict(market=self.m,arm=arm,date=self.v.index,
                                            alarm=alarm.to_numpy(),two_leg=self.valid.to_numpy(),
                                            target_changed=active.to_numpy(),
                                            native_a=self.base[self.idx,self.ia[self.idx]],
                                            native_b=self.base[self.idx,self.ib[self.idx]]))
                    for f in ('A','B','multiplier','rebalance','exposure_after','n_held'):
                        audit[f]=d['nav'][f].iloc[self.idx].to_numpy()
                    audit['prior_nav_diff']=delta.iloc[self.idx].to_numpy()
                    audit['orders']=audit.date.map(d['eseguiti'].groupby('date').size()).fillna(0).astype(int)
                    audits.append(audit)
            om,pre=self.omissions(arm,alarm,original)
            omissions.extend(om)
            prefix.extend(pre)
            print(self.m,arm,len(om),'signals',int(active.sum()),'targets',flush=True)
        data={}
        for k in logs[0]:
            old=pd.read_pickle(f'tmp/base_{self.m}_{k}.pkl')
            data[k]=pd.concat(([old] if group==0 else [])+[l[k] for l in logs],ignore_index=True)
        data.update(signals=pd.concat(audits,ignore_index=True),omissions=pd.DataFrame(omissions),
                    prefix=pd.DataFrame(prefix),parity=pd.DataFrame(parity))
        return data

def worker(job):
    m,s,group=job
    return Run(m,s).evaluate(group)

def paths(s):
    with ProcessPoolExecutor(max_workers=6) as pool:
        out=list(pool.map(worker,[(m,s,i) for m in M for i in [0,1]]))
    return {k:pd.concat([a[k] for a in out if len(a[k])],ignore_index=True) for k in out[0]}

def metrics(data):
    """Four time windows, measured from the first tradable open of each window."""
    raw=data['metriche'].set_index(KEY+['period'])
    nav=data['nav']
    fills=data['eseguiti']
    ms=data['mesi']
    proposals=data['signals']
    records=[]
    for keys,path in nav.groupby(KEY):
        m,a,sc=keys
        v=path.set_index('date').sort_index()
        assert v.index.is_unique and v.index[-1]==D
        orders=fills[(fills.market==m)&(fills.arm==a)&(fills.scenario==sc)]
        alarms=proposals[(proposals.market==m)&(proposals.arm==a)]
        logs=ms[(ms.market==m)&(ms.arm==a)&(ms.scenario==sc)]
        for label,start in PERIODS.items():
            cut=v.loc[start:]
            x=cut.nav
            assert np.isfinite(x).all() and (x>0).all()
            r=c.summary(x)
            idx=cut.index[0]
            below=x.lt(x.cummax())
            duration=below.groupby((~below).cumsum()).cumsum()
            j=orders[orders.date.ge(idx)]
            t=alarms[alarms.date.ge(idx)]
            sub=cut.iloc[:-1]
            record=dict(market=m,arm=a,scenario=sc,period=label,**r,
                        orders=len(j),tickets=len(j),fees=j.fee.sum(),impact=j.fee.sum()-len(j),
                        annual_turnover=(j.notional.abs()/j.date.map(x)).sum()/(2*r['years']),
                        stops=j.kind.eq('STOP').sum(),stop_slip=j.stop_slip.sum(),reentries=sub.reentries.sum(),
                        underwater_days=below.sum(),longest_underwater=duration.max(),underwater_share=below.mean(),
                        avg_exposure=sub.exposure_open.mean(),blocked=sub.blocked.sum(),
                        maxdd_date=(x/x.cummax()).idxmin(),alarms=t.alarm.sum(),targets=t.target_changed.sum(),
                        maxdrawdown_abs=-r['maxdd'])
            if label!='active':
                baseline=raw.loc[keys+(label,)]
                for col in ['cagr','maxdd','final','orders','tickets','fees','annual_turnover','avg_exposure','stops']:
                    assert abs(record[col]-baseline[col])<1e-10
            if label!='full':
                assert abs(logs.loc[logs.opening.ge(idx),'log'].sum()-r['log'])<1e-11
            records.append(record)
    result=pd.DataFrame(records)
    assert len(result)==384
    return result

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
                assert len(w)==x.alarms and w.eligible.sum()==x.targets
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
    assert matrix.shape==(58,45)
    bands=[]
    for label,start in [('main','2022-01'),('active','2022-07'),('since_2023','2023-01')]:
        for block in stats.BLOCCHI:
            bands.append(common_bands(matrix.loc[start:],block).reset_index().assign(period=label))
    bands=pd.concat(bands,ignore_index=True)
    table=pd.DataFrame(comparisons)
    selected=bands[(bands.period=='main')&(bands.block==6)]
    table=table.merge(selected,on=['market','arm','ref'],validate='1:1')
    tests=[]
    for arm in ARMS:
        b=selected[selected.arm.eq(arm)&selected.ref.isin(controls)]
        infer=t3.ammissione(b)
        for m in M:
            r=table[(table.market==m)&(table.arm==arm)].set_index('ref')
            x=r.loc['UNICA']
            crit=t3.criteri(x.delta,r.at['F7','delta'],x.min_stress,x.min_dd,x.log_no3,x.delta_2023,x.min_omission)
            incremental=r.at[MATCH[arm],'delta']>0 if arm in MATCH else True
            tests.append(dict(market=m,arm=arm,**crit,inference=infer,
                              positive_vs_matched=incremental if arm in MATCH else None,
                              pass_market=all(crit.values()) and infer and incremental))
    tests=pd.DataFrame(tests)
    tests['pass_all']=tests.groupby('arm').pass_market.transform('all')
    return table,bands,tests

def export(name,table,folder,compact=False):
    target=Path(folder)/('conto_'+name+'.csv'+('.xz' if compact else ''))
    options={'compression':{'method':'xz','preset':3}} if compact else {}
    table.to_csv(target,index=False,**options)

def finalize(data,folder=OUT):
    metrics_frame=metrics(data)
    compare,bands,criteria=analyze(data,metrics_frame)
    logs=data['mesi'].drop(columns=['intervention','decision'])
    audits=data['signals']
    flags=audits[['market','arm','date','alarm','target_changed']].copy()
    flags['month']=flags.date.dt.strftime('%Y-%m')
    logs=logs.merge(flags.drop(columns='date'),on=['market','arm','month'],how='left',validate='m:1')
    assert set(logs.loc[logs.alarm.isna(),'arm'])==set(c.CONTROL)
    for col in ['alarm','target_changed']:
        logs[col]=logs[col].eq(True)
    totals=logs.assign(year=logs.month.str[:4]).groupby(KEY+['year']).log.agg(['size','sum']).reset_index()
    totals['growth']=np.expm1(totals['sum'])
    nav=data['nav'].copy()
    trades=c.check_sessions(data['eseguiti'])
    assert not (trades.date_unknown|trades.off_session).any()
    pos=data['posizioni'].copy()
    rec=data['riconciliazione'].drop(columns=['trail_changes','first_decision','first_path_difference'])
    assert len(rec)==96 and rec.max_positions.max()<=2 and rec.min_cash.min()>-1e-7
    assert rec[['max_nav','max_quantity','max_cash','max_native']].max().max()<1.e-7
    assert len(data['prefix'])==126 and data['prefix'].error.max()<1.e-7
    assert len(data['omissions'])==audits.alarm.sum() and len(audits)==1044
    assert len(data['parity'])==24
    assert len(logs)==58*96
    # Compare like-for-like decisions and preserve dates where nominal triggers were inapplicable.
    diffs=[]
    for arm,ref in MATCH.items():
        fields=['market','date','alarm','target_changed','two_leg','orders','exposure_after']
        w=audits[audits.arm.eq(arm)][fields].merge(audits[audits.arm.eq(ref)][fields],
            on=['market','date','two_leg'],validate='1:1',suffixes=('_toto','_control'))
        w['signal_diff']=w.alarm_toto!=w.alarm_control
        w['target_diff']=w.target_changed_toto!=w.target_changed_control
        diffs.append(w.assign(arm=arm,ref=ref))
    discord=pd.concat(diffs,ignore_index=True)
    for name,d in [('metriche',metrics_frame),('confronti',compare),('bande',bands),('criteri',criteria),
                   ('anni',totals),('riconciliazione',rec),('disaccordi',discord),('segnali',audits),
                   ('omissioni',data['omissions']),('prefissi',data['prefix']),('parita',data['parity'])]:
        export(name,d,folder)
    export('mesi',logs,folder,True)
    # Share derived account records, anonymised per market. Omit all market prices and security identifiers.
    for m in M:
        n=nav[nav.market.eq(m)].copy()
        t=trades[trades.market.eq(m)].copy()
        p=pos[pos.market.eq(m)].copy()
        ids={x:i for i,x in enumerate(sorted(set(n.a)|set(n.b)|set(p.ticker)|set(t.ticker)))}
        for frame,cols in [(n,['a','b']),(t,['ticker']),(p,['ticker'])]:
            for col in cols:
                frame[col]=frame[col].map(ids)
                assert frame[col].notna().all()
        for name,f,cols in [('nav',n,['nav','cash_after','a','b','A','B','multiplier','rebalance','stops','exposure_after','n_held']),
                            ('eseguiti',t,['ticker','kind','notional','fee','volume_flag','low_absent','low_above_open']),
                            ('posizioni',p,['ticker','observed'])]:
            export(name+'_'+m,f[KEY+['date']+cols].round(6),folder,True)
    print('Paths',len(rec),'signals',int(audits.alarm.sum()),'targets',int(audits.target_changed.sum()),
          'fills',len(trades),'NAV rows',len(nav),'max error',rec.max_nav.max(),flush=True)
    print(compare[compare.arm.isin(MATCH)&compare.ref.ne('F7')][['market','arm','ref','signals_differ','targets_differ',
          'delta','delta_dd','min_stress','delta_active','delta_2023','log_no3','lo','hi']].round(6).to_string(index=False),flush=True)

def main():
    start=perf_counter()
    signals=load_signals(OUT/'segnali.csv')
    data=paths(signals)
    finalize(data)
    print('Elapsed seconds',round(perf_counter()-start,1),flush=True)

if __name__=='__main__':
    main()
