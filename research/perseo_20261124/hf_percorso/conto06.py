"""HF06. One adjacent ORIG substitution at most, using HF02's native C01 engine."""
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from itertools import combinations
from functools import lru_cache
import sys
import os
import numpy as np
import pandas as pd

sys.path.insert(0,str(Path('../hf_mensile').resolve()))
from setup_data import select_panel,M,K,H,B,D,S
from prediction import common_bands
import statistica as stats
import portafoglio as t3
import conto as c
import ranking
import stima

ARMS=['Prezzo','Percorso','Toto','Stabile']
REFS=['UNICA','F7']
PAIRS=[(a,b) for a in ARMS for b in REFS]+[(b,a) for a,b in combinations(ARMS,2)]
KEY=['market','arm','scenario']
ID=K+['action']
OUT=Path('results')
OLD=Path('../hf_incremento/results')
FIELDS=ID+['slot','challenger','old','keep','position','weight','cost','veto','reason','cost_ok','quarter','latest','fit']

def write(name,d,zip=False):
    extension='.csv.xz' if zip else '.csv'
    options={'compression':{'method':'xz','preset':3}} if zip else {}
    d.to_csv(OUT/('conto_'+name+extension),index=False,**options)

def build():
    """Filter the HF02 roster before selection. Use no realized labels in this step."""
    p=select_panel()
    p['row']=np.arange(len(p))
    p=p[p.date.ge(B)]
    f=pd.read_pickle('tmp/titoli.pkl')[H+['row','fit','latest']+ARMS].copy()
    f['latest']=pd.to_datetime(f.latest)
    f['date']=pd.to_datetime(f.date)
    assert not f.duplicated(H).any() and not f.row.duplicated().any()
    assert f.fit.isin([True,False]).all()
    z=p.merge(f,on=H+['row'],validate='1:1')
    assert len(z)==len(p)==len(f)==1869
    assert z.groupby(K).fit.nunique().eq(1).all()
    assert z.loc[z.fit,'latest'].lt(z.loc[z.fit,'date'].dt.to_period('Q').dt.start_time).all()
    assert np.isfinite(z.loc[z.fit,ARMS].to_numpy()).all()
    timing=z.groupby(K,as_index=False).agg(fit=('fit','min'),latest=('latest','max'))
    s=pd.read_csv(S/'r01_previsioni.csv.gz',parse_dates=['date','latest'],float_precision='round_trip',
                  usecols=FIELDS+['old_position'])
    s=s[s.date.lt(D)].copy()
    old=pd.read_csv(OLD/'azioni.csv.xz',parse_dates=['date'],float_precision='round_trip')
    ref=['position','slot','weight','cost','veto','reason','fit','cost_ok']
    pd.testing.assert_frame_equal(s[ID+ref].sort_values(ID).reset_index(drop=True),
                                  old[ID+ref].sort_values(ID).reset_index(drop=True),check_exact=True)
    assert len(s)==2619 and s.action.eq(0).sum()==174 and s.fit.all()
    s=s.drop(columns=['fit','latest']).merge(timing,on=K,validate='m:1')
    assert len(s)==2619
    candidate=s.action.ne(0)
    active=s.loc[candidate]
    z=z.set_index(H)
    def side(key,field):
        index=pd.MultiIndex.from_frame(active[K+[key]])
        return z[field].reindex(index).to_numpy()
    top=side('old','in10') & side('challenger','in10')
    pos=side('challenger','position')
    prior=side('old','position')
    assert np.array_equal(pos,active.position.to_numpy())
    assert np.array_equal(prior[top],active.old_position.to_numpy()[top])
    s['adjacent']=False
    s.loc[candidate,'adjacent']=top & (abs(pos-prior)==1)
    for name in ['challenger','old']:
        s['row_'+name]=-1
        s.loc[candidate,'row_'+name]=side(name,'row')
    for arm in ARMS:
        s[arm]=0.
        s.loc[candidate,arm]=np.where(active.fit,(side('challenger',arm)-side('old',arm))*active.weight,0.)
        assert np.isfinite(s[arm]).all()
    sizes=s.groupby(K,as_index=False).agg(actions=('action','size'),adjacent=('adjacent','sum'))
    sizes['actions']-=1
    s=s[s.adjacent|~candidate].copy()
    only=s.groupby(K).action.transform('size').eq(1)
    s.loc[only&s.reason.eq('ok'),'reason']='no_adjacent'
    assert s.groupby(K).size().max()<=5
    assert s[~s.action.eq(0)].old_position.between(1,10).all()
    assert s[s.action.ne(0)].position.between(1,10).all()
    s=s.sort_values(ID).reset_index(drop=True)
    write('azioni',s.drop(columns=['old','challenger','keep']),True)
    audit=[]
    for (m,date),event in s.groupby(K):
        for arm in ARMS:
            proposal,action=(ranking.choose(event.assign(net=event[arm]-event.cost),'net')
                if event.fit.iat[0] and event.cost_ok.iat[0] else (0,0))
            px=event.set_index('action').loc[proposal]
            audit.append(dict(market=m,date=date,arm=arm,common_proposal=proposal,
                      common_action=action,vetoed=proposal!=action,common_net=px[arm]-px.cost,
                      entered_rank=px.position,replaced_rank=px.old_position,
                      fit=px.fit,latest=px.latest,reason=px.reason))
    common=pd.DataFrame(audit).merge(sizes,on=K,validate='m:1')
    assert len(common)==696
    return s,common

@lru_cache(maxsize=1)
def control(m):
    return c.controls(m)

def worker(job):
    m,arm,s=job
    scores=s[FIELDS].copy()
    scores['r01_gross']=scores['e01_gross']=s[arm]
    scores['r01']=scores['e01']=s[arm]-s.cost
    t3.controlla(scores)
    ctrl=control(m)
    hist=c.History(ctrl,scores,trail=False)
    ref=pd.read_pickle(f'tmp/base_{m}_metriche.pkl').query('arm=="UNICA" and scenario=="base" and period=="main"').cagr.item()
    bags=[]
    for scenario in c.CASES:
        trial=c.replay('R01',scenario,scores,history=hist)
        d=trial['decisions']
        assert trial['trail_changes']==0 and len(d)==len(hist.opportunities)==58
        assert d[d.date.isin(scores.date[~scores.fit])].action.eq(0).all()
        if d.action.eq(0).all():
            c.verify_control(m,'UNICA',scenario,hist.pk,hist.ref,trial)
        bags.append(c.ledger(m,arm,scenario,trial,hist))
        if scenario=='base':base=trial
    t3.ARMI={arm:'R01'}
    t3.TAGLI=('2024-06-14','2025-06-30',*[str(d.date()) for d in hist.days[(hist.days.year>=2022)&~hist.days.year.duplicated()]])
    result={k:pd.concat([b[k] for b in bags],ignore_index=True) for k in bags[0]}
    result['prefissi']=t3.prefissi(ctrl,m,scores,{arm:base})
    result['omissioni']=t3.omissioni(m,hist,scores,{arm:base},ref)
    print(m,arm,'changes',int(base['decisions'].action.ne(0).sum()),'omissions',len(result['omissioni']),flush=True)
    return result

def paths(s):
    logs=[]
    tasks=[]
    for m in M:
        logs.append({k:pd.read_pickle(f'tmp/base_{m}_{k}.pkl') for k in
                    ('nav','posizioni','eseguiti','mesi','metriche','riconciliazione')})
        f=s[s.market.eq(m)].reset_index(drop=True)
        tasks.extend((m,arm,f) for arm in ARMS)
    with ProcessPoolExecutor(int(os.environ.get('WORKERS','5'))) as pool:
        logs.extend(pool.map(worker,tasks))
    results={}
    for k in logs[-1]:
        rs=[x[k] for x in logs if k in x]
        results[k]=pd.concat([r for r in rs if not r.empty] or rs,ignore_index=True)
    return results

def economic(data):
    metrics=data['metriche']
    months=data['mesi']
    om=data['omissioni']
    pref=data['prefissi']
    rec=data['riconciliazione']
    assert len(rec)==72 and len(metrics)==216 and len(months)==58*72
    assert len(pref)==84 and pref.err.max()<1.e-7 and (om.empty or om.error.max()<1.e-7)
    assert rec[['max_nav','max_quantity','max_cash','max_native']].max().max()<1.e-7
    assert rec.max_positions.max()<=2 and rec.min_cash.min()>-1.e-7 and rec.trail_changes.eq(0).all()
    assert months.inference_allowed.all()
    main=metrics[metrics.period.eq('main')].set_index(KEY).sort_index()
    np.testing.assert_allclose(months.groupby(KEY).log.sum().sort_index(),main.log,atol=1.e-11,rtol=0.)
    base=months[months.scenario.eq('base')].pivot(index='month',columns=['market','arm'],values='log')
    assert base.index.tolist()==list(pd.period_range('2022-01','2026-10',freq='M').astype(str))
    assert np.isfinite(base).all().all()
    dec=data['decisioni'].query("scenario=='base'").copy()
    dec['month']=dec.date.dt.strftime('%Y-%m')
    picks=dec.pivot(index='month',columns=['market','arm'],values='action')
    scores=metrics.set_index(KEY+['period'])
    contrasts=[]; delta={}
    for m in M:
        picks[m,'UNICA']=0
        for arm,ref in PAIRS:
            y=base[m,arm]-base[m,ref]
            y=y.mask(y.abs()<1e-12,0.)
            delta[m,arm,ref]=12*y
            def gap(col='cagr',case='base',period='main'):
                d=scores.at[(m,arm,case,period),col]-scores.at[(m,ref,case,period),col]
                return d if abs(d)>1e-12 else 0.
            v=main.loc[(m,arm,'base')]
            w=om[(om.market==m)&(om.arm==arm)&om.level.eq('decisione')]
            assert len(w)==v.changes
            omit=w.without+gap()-(
                v.cagr-main.at[(m,'UNICA','base'),'cagr'])
            row=dict(market=m,arm=arm,ref=ref,cagr=v.cagr,maxdd=v.maxdd,changes=v.changes,
                delta=gap(),delta_dd=gap('maxdd'),delta_turnover=gap('annual_turnover'),
                delta_orders=gap('orders'),delta_fees=gap('fees'),delta_stops=gap('stops'),
                delta_exposure=gap('avg_exposure'),delta_cost=gap(case='cost'),delta_lag=gap(case='lag'),
                delta_joint=gap(case='joint'),min_stress=min(gap(case=s) for s in t3.SCENARI[1:]),
                min_dd=min(gap('maxdd',case=s) for s in t3.SCENARI),
                delta_full=gap(period='full'),delta_2023=gap(period='since_2023'),
                totale_log=y.sum(),top3='|'.join(y.nlargest(3).index),
                log_no_best=y.sum()-y.max(),residuo_log=t3.residuo(y),
                months_better=int(y.gt(0.).sum()),months_worse=int(y.lt(0.).sum()),
                omissions=len(w),min_omission=omit.min() if len(w) else gap(),
                critical_date=w.loc[omit.idxmin(),'date'] if len(w) else pd.NaT)
            if ref!='F7':
                different=picks[m,arm].ne(picks[m,ref])
                if not different.any():assert y.abs().max()<1.e-10
                row.update(different=int(different.sum()),log_on_different=y[different].sum(),
                           log_other=y[~different].sum())
            contrasts.append(row)
    mat=pd.DataFrame(delta)
    mat.columns.names=['market','arm','ref']
    assert mat.shape==(58,42)
    bands=[]
    for label,first in [('main','2022-01'),('since_2023','2023-01')]:
        for block in stats.BLOCCHI:
            bands.append(common_bands(mat.loc[first:],block).reset_index().assign(period=label))
    bands=pd.concat(bands,ignore_index=True)
    z=pd.DataFrame(contrasts)
    primary=bands[bands.period.eq('main')&bands.block.eq(6)]
    z=z.merge(primary,on=['market','arm','ref'],validate='1:1')
    np.testing.assert_allclose(z.estimate,12*z.totale_log/z.n,atol=1.e-12)
    t3.ARMI=dict.fromkeys(ARMS,'R01')
    screen=t3.schermo(metrics,primary[primary.ref.isin(REFS)],z,om)
    parent={'Prezzo':'UNICA','Percorso':'Prezzo','Toto':'Percorso','Stabile':'Prezzo'}
    screen['control']=screen.arm.map(parent)
    lookup=z.set_index(['market','arm','ref']).delta
    screen['increment']=lookup.reindex(pd.MultiIndex.from_frame(screen[['market','arm','control']])).to_numpy()
    screen['ok_increment']=screen.increment>0
    screen['pass_market']=screen.ok_economico&screen.ok_increment
    screen['pass_all']=screen.groupby('arm').pass_market.transform('all')
    write('criteri',screen)
    write('confronti',z)
    write('bande',bands)
    write('riconciliazione',rec)
    write('prefissi',pref)
    write('metriche',metrics)
    write('mesi',months,True)
    write('omissioni',om.assign(family=om.groupby(['market','arm','family'],sort=True).ngroup()),True)
    year=months.assign(year=months.month.str[:4]).groupby(KEY+['year']).log.agg(['sum','size']).reset_index()
    write('anni',year.assign(growth=np.expm1(year['sum'])))
    print('Pass',screen.groupby('arm').pass_all.first().to_dict(),flush=True)
    print(z[z.ref.eq('UNICA')].pivot(index='arm',columns='market',values='delta').mul(100).round(4),flush=True)

def signal_report(data,s,common):
    dec=data['decisioni']
    matched=dec.merge(common,on=K+['arm'],validate='m:1',suffixes=('','_ref'))
    assert len(matched)==4*len(common)
    for col in ['common_action','common_proposal']:
        assert matched[col].equals(matched[col+'_ref'])
    # Outcomes enter here only, after every simulation, including omissions, is frozen.
    y=stima.etichette(select_panel())
    labels=y.set_index(H).y
    v=s[['market','date','action','old','challenger','slot','position','old_position','weight','cost']].copy()
    z=common.merge(v,left_on=K+['common_action'],right_on=ID,validate='m:1')
    active=z.action.ne(0)
    def side(key):
        return labels.reindex(pd.MultiIndex.from_frame(z[K+[key]])).to_numpy()
    z['utility']=np.where(active,z.weight*(side('challenger')-side('old'))-z.cost,0.)
    z=z.merge(y[K+['valid']].drop_duplicates(),on=K,validate='m:1')
    z['utility']=z.utility.where(z.valid)
    assert z.utility.notna().equals(z.valid)
    z['month']=z.date.dt.strftime('%Y-%m')
    n=z[z.valid].groupby('month').market.nunique()
    z['common']=z.month.isin(n[n==3].index)
    assert z.common.sum()==51*3*4
    z=z.drop(columns=['old','challenger','action'])
    base=dec.loc[dec.scenario.eq('base'),K+['arm','action','proposal','reason','orders_on_day','buy_on_day',
             'scheduled','blocked_on_day','net','proposal_net','proposal_cost','cost','plan_orders','diverged']]
    table=z.rename(columns={'reason':'initial_reason','cost':'common_cost'}).merge(base,on=K+['arm'],validate='1:1')
    fields=['action','proposal','common_action','common_proposal','utility']
    parent=table[table.arm.eq('Prezzo')][K+fields].rename(columns={k:k+'_price' for k in fields})
    table=table.merge(parent,on=K,validate='m:1')
    for col in fields[:-1]:table[col+'_diff']=table[col].ne(table[col+'_price'])
    table['utility_gain']=table.utility-table.utility_price
    actual=v[ID+['slot','position','old_position','weight']]
    table=table.merge(actual,on=ID,how='left',suffixes=('_common',''),validate='m:1')
    assert len(table)==696 and table.slot.notna().all()
    write('segnali',table)
    rows=[]
    for (m,arm),r in table.groupby(['market','arm']):
        subset=r[r.common]
        rows.append(dict(market=m,arm=arm,n=len(r),dates_available=r.adjacent.gt(0).sum(),
          alternatives=r.adjacent.sum(),proposals=r.proposal.ne(0).sum(),changes=r.action.ne(0).sum(),
          vetoes=r.reason.eq('veto').sum(),higher_rank=((r.action!=0)&(r.position<r.old_position)).sum(),
          lower_rank=((r.action!=0)&(r.position>r.old_position)).sum(),
          buys=(r.action.ne(0)&r.buy_on_day).sum(),plan_orders=r.plan_orders.sum(),
          proposal_diff=r.proposal_diff.sum(),action_diff=r.action_diff.sum(),
          only_method=((r.action!=0)&(r.action_price==0)).sum(),
          only_price=((r.action==0)&(r.action_price!=0)).sum(),
          switched=((r.action!=0)&(r.action_price!=0)&r.action_diff).sum(),
          common_proposals=r.common_proposal.ne(0).sum(),common_changes=r.common_action.ne(0).sum(),
          common_proposal_diff=r.common_proposal_diff.sum(),common_action_diff=r.common_action_diff.sum(),
          path_divergences=r.diverged.sum(),n_complete=len(subset),utility=subset.utility.mean(),
          utility_gain=subset.utility_gain.mean(),common_count_diff=subset.common_action_diff.sum()))
    overview=pd.DataFrame(rows)
    assert (overview.only_method+overview.only_price+overview.switched).equals(overview.action_diff)
    write('diagnosi',overview)
    print(overview[['market','arm','dates_available','alternatives','proposals','changes','proposal_diff','action_diff']].to_string(index=False),flush=True)

def export(data):
    nav=data['nav'].copy()
    trades=c.check_sessions(data['eseguiti']).copy()
    assert not (trades.date_unknown|trades.off_session).any()
    pos=data['posizioni'].copy()
    dec=data['decisioni'].copy()
    quotes=data['preventivi'].copy()
    parity=[]
    # Archived HF02 exports are rounded only after full-precision verification.
    for m in M:
        old=pd.read_csv(OLD/f'nav_{m}.csv.xz',parse_dates=['date'])
        check=nav[nav.market.eq(m)&nav.arm.isin(REFS)]
        compare=check.merge(old,on=KEY+['date'],validate='1:1')
        assert len(check)==len(compare)
        for col in ['rebalance','stops','n_held','blocked','stale_open']:
            assert compare[col+'_x'].equals(compare[col+'_y'])
        err={col:abs(compare[col+'_x']-compare[col+'_y']).max() for col in ['nav','cash_after','exposure_after']}
        assert max(err.values())<5.01e-7
        parity.append(dict(market=m,n=len(check),**err))
    write('parita_HF02',pd.DataFrame(parity))
    checks=trades.groupby(KEY).agg(fills=('date','size'),unknown=('date_unknown','sum'),
        off_session=('off_session','sum'),volume_flags=('volume_flag','sum'),
        missing_low=('low_absent','sum'),low_above_open=('low_above_open','sum')).reset_index()
    write('sedute',checks)
    # Identifiers support comparisons across methods within one market only.
    dec['locked_count']=dec.locked.str.split().str.len()
    dec=dec.drop(columns=['locked','family'])
    quotes=quotes.drop(columns=['challenger'])
    write('preventivi',quotes,True)
    result=[]
    for m in M:
        n=nav[nav.market==m].copy()
        t=trades[trades.market==m].copy()
        p=pos[pos.market==m].copy()
        d=dec[dec.market==m].copy()
        groups=[(p,['ticker']),(t,['ticker']),(n,['a','b']),(d,['challenger','proposed','a','b'])]
        ids={s:i for i,s in enumerate(sorted(set().union(*(set(f[col]) for f,cols in groups for col in cols))))}
        for frame,cols in groups:
            for col in cols:
                frame[col]=frame[col].map(ids)
                assert frame[col].notna().all()
        result.append(d)
        for name,frame,cols in [
            ('nav',n,['nav','cash_after','action','a','b','A','B','rebalance','stops','blocked','reentries','n_held','stale_open','exposure_after']),
            ('eseguiti',t,['ticker','kind','action','notional','fee','volume_flag','low_absent','low_above_open']),
            ('posizioni',p,['ticker','observed'])]:
            small=frame[KEY+['date']+cols].copy()
            for col in ['nav','cash_after','exposure_after','notional','fee']:
                if col in small:small[col]=small[col].round(6)
            write(name+'_'+m,small.sort_values(['date','scenario','arm'],kind='stable'),True)
    write('decisioni',pd.concat(result,ignore_index=True),True)
    print('Paths',len(checks),'fills',len(trades),'NAV',len(nav),'highest error',
          data['riconciliazione'].max_nav.max(),'omissions',
          data['omissioni'].level.value_counts().to_dict(),flush=True)

def main():
    parity=pd.read_csv(OUT/'parita.csv')
    assert len(parity)==36 and parity.max_nav.max()<1.e-7
    s,common=build()
    data=paths(s)
    economic(data)
    signal_report(data,s,common)
    export(data)

if __name__=='__main__':main()
