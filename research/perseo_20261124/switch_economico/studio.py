"""Confronti economici a coppie e replay della regola definita in PROTOCOLLO.md."""
import argparse
import os
import pickle
import sys
import warnings
from pathlib import Path
import numpy as np
import pandas as pd

HERE=Path(__file__).resolve().parent
PROJECT=Path(os.environ.get('PERSEO_PROJECT',HERE.parent)).resolve()
U110=Path(os.environ.get('PERSEO_U110',PROJECT/'u110')).resolve()
OUT=Path(os.environ.get('PERSEO_ANALISI',HERE/'risultati')).resolve()
OUT.mkdir(parents=True,exist_ok=True)
sys.path.insert(0,str(U110))
from rientri import family_table,work,market,native
from prova import frame,rotations,build_tapes
from selezione import CUT

MARKETS=('USA','EU','TR')
FEATURES=['breve','residuo','conferma','peso']
FEE=.0015
INITIAL=10000.
END=market.LAST

def log_advantage(w,kept,old,new,fee=FEE):
    effective=(w*(1-fee)-2/INITIAL)/(1+fee)
    common=(1-w)*(1+kept)
    return np.log((common+effective*(1+new))/(common+w*(1+old)))

def load_market(name,phase):
    with (work/f'{name}_{phase}.pkl').open('rb') as f:return pickle.load(f)

def prices(name,end):
    with np.load(work/'corrette'/f'{name}.npz') as raw:
        ds=pd.DatetimeIndex(raw['dates'])
        n=ds.searchsorted(end,side='right')
        return [pd.DataFrame(raw[k][:n],index=ds[:n],columns=raw['names']) for k in ('open','close')]

def oracle_archive(name,archive):
    m,_=load_market(name,'full')
    op,_=prices(name,END)
    items=pd.read_csv(archive/f'sfidante_{name}.csv',parse_dates=['start'])
    horizons=pd.read_csv(archive/f'opportunita_{name}.csv',parse_dates=['start','end']).set_index('start').end
    records=[]
    for row in items.itertuples():
        plan=m.plans.loc[row.start]
        assert row.old in (plan.a,plan.b)
        rest=plan.b if row.old==plan.a else plan.a
        weight=plan.quota_a_se_coppia if row.old==plan.a else plan.quota_b_se_coppia
        end=horizons[row.start]
        move=op.loc[end,rest]/op.loc[row.start,rest]-1
        g=log_advantage(weight,move,row.forward_incumbent,row.forward_challenger)
        records.append(dict(market=name,start=row.start,end=end,weight=weight,delta_log=g,spread=row.terminal_advantage))
    return pd.DataFrame(records)

def proposals(name,phase):
    m,_=load_market(name,phase)
    last=m.days[-1]
    op,cl=prices(name,last)
    logret=np.log(cl).diff()
    families=family_table(name)
    with warnings.catch_warnings():
        warnings.simplefilter('ignore',RuntimeWarning)
        panel=frame(name,work/'corrette',last)
    rows=[]
    for date,g in panel[panel.date>=m.days[0]].groupby('date'):
        if name=='EU':start=date
        elif date<last:start=m.days[m.days.get_loc(date)+1]
        else:continue
        if start not in m.plans.index:continue
        plan=m.plans.loc[start]
        if pd.isna(plan.a) or pd.isna(plan.b):continue
        pair=[plan.a,plan.b]
        fam=[families.get(t,t) for t in pair]
        g=g.copy().set_index('family')
        if not set(fam).issubset(g.index):continue
        assert (g.known<start).all() and plan.known<start
        g['breve']=g.recent.rank(pct=True)
        g['residuo']=g.resid6.rank(pct=True)
        peers=g.groupby('cluster').breve
        g['conferma']=(peers.transform('sum')-g.breve)/(peers.transform('count')-1).replace(0,np.nan)
        outsiders=g.loc[~g.cluster.isin(g.loc[fam,'cluster'])].dropna(subset=FEATURES[:3]).copy()
        if outsiders.empty:continue
        outsiders['score']=outsiders[FEATURES[:3]].min(axis=1)
        best=outsiders.sort_values(['score','residuo','ticker'],ascending=[False,False,True]).iloc[0]
        k=m.plans.index.get_loc(start)
        end=m.plans.index[k+1] if k+1<len(m.plans) else pd.NaT
        if pd.isna(end) and phase=='full' and start<last:end=last
        w=plan.quota_a_se_coppia if np.isfinite(plan.quota_a_se_coppia) else .5
        for i,col in enumerate(('a','b')):
            old,kept=pair[i],pair[1-i]
            weight=w if i==0 else 1-w
            proposal=plan[['a','b']].copy()
            proposal[col]=best.ticker
            # Reserve veto is based solely on known rankings and past returns.
            h=logret.loc[logret.index<start,[kept,best.ticker]].tail(63).dropna()
            corr=h.iloc[:,0].corr(h.iloc[:,1]) if len(h)>=45 else np.nan
            obs=dict(market=name,formation=date,start=start,end=end,leg=col,old=old,kept=kept,
                     new=best.ticker,a=proposal.a,b=proposal.b,corr=corr,trend=plan.trend_riserva,
                     peso=weight,delta_log=np.nan)
            for var in FEATURES[:3]:
                base=g.at[fam[i],var]
                obs[var]=float(best[var])-(float(base) if np.isfinite(base) else .5)
            if pd.notna(end):
                ts=[kept,old,best.ticker]
                r=op.loc[end,ts].div(op.loc[start,ts])-1
                if np.isfinite(r).all():obs['delta_log']=log_advantage(weight,*r)
            rows.append(obs)
    tab=pd.DataFrame(rows)
    for leg in ('a','b'):
        part=tab.loc[tab.leg.eq(leg)]
        confirm=market.reserve_confirm(name,part.set_index('start')[['a','b']])
        tab.loc[part.index,'eligible']=~(part['corr'].ge(.8) & part.trend.notna() & ~confirm)
    tab.eligible=tab.eligible.astype(bool)
    return tab

def decide(phase):
    h=pd.concat([pd.read_csv(OUT/f'proposte_{phase}_{m}.csv',parse_dates=['start','formation','end']) for m in MARKETS],ignore_index=True)
    h['cohort']=h.formation.dt.to_period('M').astype(str)
    h['stima']=np.nan;h['se']=np.nan;h['valore']=np.nan;h['cambia']=False;h['mesi_training']=0
    for start,ix in h.groupby('start').groups.items():
        past=h[h.eligible & h.end.lt(start) & h.delta_log.notna()]
        months=past.cohort.nunique()
        h.loc[ix,'mesi_training']=months
        if months<24:continue
        assert past.end.max()<start
        x=np.column_stack([np.ones(len(past)),past[FEATURES].to_numpy()])
        y=past.delta_log.to_numpy()
        weights=1/past.groupby('cohort').cohort.transform('size').to_numpy()
        gram=(x.T*weights)@x+np.diag([0,1,1,1,1])
        inv=np.linalg.inv(gram)
        beta=inv@(x.T@(weights*y))
        score=x*(weights*(y-x@beta))[:,None]
        sums=pd.DataFrame(score).groupby(past.cohort.to_numpy()).sum().to_numpy()
        cov=inv@(sums.T@sums)@inv*months/(months-1)
        q=np.column_stack([np.ones(len(ix)),h.loc[ix,FEATURES].to_numpy()])
        pred=q@beta
        se=np.maximum(0,(q@cov*q).sum(axis=1))**.5
        h.loc[ix,['stima','se','valore']]=np.column_stack([pred,se,pred-se])
        for _,grp in h.loc[ix].groupby('market'):
            allowed=grp[grp.eligible & grp.valore.gt(0)]
            if len(allowed):
                best=allowed.valore.idxmax()
                h.loc[best,'cambia']=True
    h.to_csv(OUT/f'decisioni_{phase}.csv',index=False)
    return h

def replay(name,inputs):
    hist={};stats=[];test=[];navlog=[]
    module,engine=market.load_reentry(inputs)
    macro=market.macro(inputs,work/'corrette')
    for phase in ('full','prefix'):
        m,original_tape=load_market(name,phase)
        last=m.days[-1]
        decisions=pd.read_csv(OUT/f'decisioni_{phase}.csv',parse_dates=['start'])
        mine=decisions[decisions.market.eq(name) & decisions.cambia].set_index('start')
        if phase=='full':saved=mine.copy()
        else:
            chk=saved.loc[:last]
            pd.testing.assert_frame_equal(chk[['leg','old','new','stima','se']],mine[['leg','old','new','stima','se']],rtol=1e-10,atol=1e-12)
        plan=m.plans.copy()
        for day,row in mine.iterrows():
            assert plan.at[day,row.leg]==row.old
            plan.at[day,row.leg]=row.new
        alt=market.prepare(name,work/'corrette',macro.loc[:last],end=last,plans=plan)
        assert alt.reserve.target.eq(1).all()
        alt_tape=build_tapes(alt)[0]['CONTROLLO']
        for rule,reg,tape in [('U109',m,original_tape),('CAMBIO',alt,alt_tape)]:
            for fee,lag in [(15,0),(30,0),(15,1)]:
                nav,orders,_=native.simulate(reg,tape,'CONTROLLO',fee,lag,0,module,engine)
                key=(rule,fee,lag)
                if phase=='prefix':
                    nn,oo=hist[key]
                    error=np.max(np.abs(nn.loc[nav.index]-nav))
                    assert error<2e-6
                    pd.testing.assert_frame_equal(oo[oo.date<=last].reset_index(drop=True),orders.reset_index(drop=True),atol=2e-6,rtol=1e-10)
                    test.append(dict(market=name,rule=rule,fee=fee,lag=lag,check='prefix',error=error))
                    continue
                hist[key]=(nav,orders)
                if rule=='U109':
                    archive=PROJECT/'u109/risultati'
                    tag='INTRAMESE' if name=='TR' else 'SOSTITUTO'
                    raw=pd.read_csv(archive/f'nav_{name}.csv.gz',parse_dates=['date']).query('method==@tag and bps==@fee and lag==@lag').set_index('date').nav
                    error=(raw-nav).abs().max()
                    assert raw.index.equals(nav.index) and error<2e-6
                    if (fee,lag)==(15,0):
                        oo=pd.read_csv(archive/f'ordini_{name}.csv.gz',parse_dates=['date']).query('method==@tag and bps==15 and lag==0')
                        pd.testing.assert_frame_equal(orders,oo[list(orders)].reset_index(drop=True),atol=2e-6,rtol=1e-10)
                    test.append(dict(market=name,rule=rule,fee=fee,lag=lag,check='U109',error=error))
                cal=rotations('selezione_regionale.csv',name).index
                pivot=cal[cal.year==2024][0]
                for label,s in [('full',nav),('pre24',nav.loc[:pivot]),('dal24',nav.loc[pivot:])]:
                    stats.append(dict(market=name,rule=rule,fee=fee,lag=lag,period=label,**native.metrics(s,orders,cal)))
                log=np.log(nav.loc[cal].to_numpy()[1:]/nav.loc[cal].to_numpy()[:-1])
                mask=cal[:-1].year!=2025
                d=(cal[1:]-cal[:-1]).days.to_numpy()
                stats.append(dict(market=name,rule=rule,fee=fee,lag=lag,period='senza2025',cagr=np.expm1(log[mask].sum()*365.2425/d[mask].sum())))
                navlog.append(nav.rename('nav').rename_axis('date').reset_index().assign(rule=rule,fee=fee,lag=lag))
    pd.DataFrame(stats).to_csv(OUT/f'metriche_{name}.csv',index=False)
    pd.DataFrame(test).to_csv(OUT/f'controlli_{name}.csv',index=False)
    pd.concat(navlog).to_csv(OUT/f'nav_{name}.csv.gz',index=False)

if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('stage',choices=['prepare','fit','replay'])
    a.add_argument('--market',choices=MARKETS)
    a.add_argument('--archive',type=Path)
    a.add_argument('--inputs',type=Path)
    args=a.parse_args()
    if args.stage=='prepare':
        oracle_archive(args.market,args.archive).to_csv(OUT/f'u94_{args.market}.csv',index=False)
        for stage in ('full','prefix'):
            proposals(args.market,stage).to_csv(OUT/f'proposte_{stage}_{args.market}.csv',index=False)
    elif args.stage=='fit':
        for stage in ('full','prefix'):decide(stage)
    else:replay(args.market,args.inputs)
