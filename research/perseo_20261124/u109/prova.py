"""Verifica due modalità indipendenti di trasferimento sul conto nativo U108."""
import argparse
from pathlib import Path
import sys
import warnings
from zipfile import ZipFile
import numpy as np
import pandas as pd

HERE=Path(__file__).resolve().parent
PROJECT=HERE.parent
sys.path.insert(0,str(PROJECT/'u108'))
from selezione import (market,rotations,metadata,weight_signal,HOMOLOGUES,build_tapes,
                       simulate,metrics,save,frame,CUT,pairs)
from posizioni import selection,book_at_close
from bars import INPUT,from_csv

OUT=HERE/'risultati'
BM_OLD={'USA':'SPY','EU':'SXR8.DE','TR':'IE00B5BMR087'}


def incumbent(name,cache,end):
    if name=='EU':
        plans,_=pairs(name,cache,end)
        return plans['OMOLOGHI']
    plans,_=selection(name,cache,end)
    return plans['POSIZIONI']


def source_prices(name,close,missing,inputs):
    # These quotations describe the source. Only members of the local roster can be purchased.
    if name=='TR' or not missing:return close
    prefix=('raw/_repeat1/' if name=='USA' else 'inputs/eu/source_v4/input/EU165_SPECIALISTS_20261029/prices/')
    others={}
    with ZipFile(next(inputs.rglob(INPUT['base'][0]))) as base,ZipFile(next(inputs.rglob(INPUT['tail'][0]))) as tail:
        for t in sorted(missing):
            key='eu_original_retest_20261031/'+prefix+t+'.csv'
            follow=f'quotes/{name}_{t}.csv'
            if key not in base.NameToInfo or follow not in tail.NameToInfo:continue
            old=from_csv(base,key).rename(columns=str.lower).loc[:'2026-07-01']
            end=from_csv(tail,follow)
            joined=pd.concat([old.close.where(old.volume>0), (end.adj_close*end.bridge_scale_only).where(end.Volume>0)])
            assert joined.index.is_unique
            others[t]=joined
    return close.join(pd.DataFrame(others),how='left')


def risky(tickers,market_name):
    if len(tickers)>2:
        return [t for t in tickers if t!=BM_OLD[market_name]]
    return list(tickers)


def fit_proxy(source,cols,daily,bm,trade):
    ix=daily.index.searchsorted(trade)
    hist=daily.iloc[max(0,ix-126):ix]
    if source not in hist or len(hist)!=126 or not len(cols):return None
    cols=list(cols)
    loss=[]
    for seg in (hist.iloc[:63],hist.iloc[63:]):
        y=seg[source]-seg[bm]
        x=seg[cols].sub(seg[bm],axis=0)
        err=x.sub(y,axis=0)
        paired=err.notna()
        denom=paired.mul(y.pow(2),axis=0).sum(axis=0).replace(0,np.nan)
        loss.append((err.pow(2).sum()/denom).where(paired.sum()>=50))
    worst=pd.concat(loss,axis=1).max(axis=1,skipna=False).dropna()
    accepted=worst[worst<1.-1e-10].sort_values(kind='stable')
    if accepted.empty:return None
    t=accepted.index[0]
    return t,float(accepted[t])


def amend(source,pool,meta,fallback,name,*,extra=False,daily=None,trade=None):
    families=pool.set_index('family')
    chosen=[];used=set();groups=set();unmet=[]
    def put(t,reason,loss=np.nan):
        if t not in meta.index:return False
        f=meta.at[t,'family']
        if f not in families.index:return False
        row=families.loc[f]
        if f in used or row.cluster in groups:return False
        chosen.append((row.ticker,reason,loss))
        used.add(f);groups.add(row.cluster)
        return True
    for t in source:
        if len(chosen)<2:put(t,'diretto')
    for t in source:
        if len(chosen)>=2:break
        if t not in meta.index:
            if not any(put(alt,'omologo') for alt in HOMOLOGUES[name].get(t,[])):unmet.append(t)
    if extra:
        for t in unmet:
            if len(chosen)>=2:break
            eligible=pool[~pool.family.isin(used)&~pool.cluster.isin(groups)]
            proxy=fit_proxy(t,eligible.ticker,daily,market.BM[name],trade)
            if proxy is not None:put(proxy[0],'proxy_'+t,proxy[1])
    for t in fallback:
        if len(chosen)<2:put(t,'ripiego')
    return chosen


def check(plan,day,names,op,close,confirm):
    a,b=names
    if not confirm and pd.notna(plan.trend_riserva):
        h=np.log(close[[a,b]].loc[close.index<day].tail(64)).diff().dropna()
        if len(h)>=45 and h.iloc[:,0].corr(h.iloc[:,1])>=.8:return None
    plan=plan.copy()
    plan.a,plan.b=a,b
    wa,wb,n=weight_signal(op,close,day,[a,b])
    plan.quota_a_se_coppia,plan.quota_b_se_coppia,plan.osservazioni=wa,wb,n
    return plan


def build(name,cache,inputs,end):
    original=rotations('selezione_regionale.csv',name).loc[:end]
    legacy=rotations('piani_rotazioni.csv',name).loc[:end]
    base=incumbent(name,cache,end)
    meta=metadata(name)
    with np.load(cache/(name+'.npz')) as bars:
        days=pd.DatetimeIndex(bars['dates'])
        n=days.searchsorted(end,side='right');days=days[:n]
        names=pd.Index(bars['names'])
        op,cl=(pd.DataFrame(bars[k][:n],index=days,columns=names) for k in ('open','close'))
    with warnings.catch_warnings():
        warnings.simplefilter('ignore',RuntimeWarning)
        roster=frame(name,cache,end)[['date','known','ticker','family','cluster']]
    rosters={d:g for d,g in roster.groupby('date')}
    journal=pd.read_csv(PROJECT/f'u90/risultati/ORDINI_{name}.csv.gz',parse_dates=['date']).query(
        "method=='MOMENTUM_2020' and bps==15 and lag==0 and date<=@end and signed_notional>0")
    buys={d:set(g.ticker) for d,g in journal.groupby('date')}
    inquiry=original.index.union(pd.DatetimeIndex(buys)).intersection(days)
    holdings=book_at_close(name,inquiry,end)
    missing=(set(journal.ticker)|set(legacy.a_old.dropna())|set(legacy.b_old.dropna()))-set(names)
    daily=np.log(source_prices(name,cl,missing,inputs)).diff()
    proposals={'SOSTITUTO':{},'INTRAMESE':{}}
    traces=[]
    for d,reg in original.iterrows():
        if d not in rosters:continue
        g=rosters[d]
        assert g.known.max()<d
        target=d if name=='EU' else (days[days.get_loc(d)+1] if d<days[-1] else None)
        if target is None or target not in base.index:continue
        old=risky(holdings[d],name)
        source=[t for t in [legacy.at[d,'a_old'],legacy.at[d,'b_old']] if pd.notna(t)] if name=='EU' else old
        ref=base.loc[target]
        selection=amend(source,g,meta,[ref.a,ref.b],name,extra=True,daily=daily,trade=target)
        if len(selection)==2 and any(reason.startswith('proxy_') for t,reason,loss in selection):
            if {r[0] for r in selection}!={ref.a,ref.b}:
                proposals['SOSTITUTO'][target]=(ref,selection,ref.known)
        seen=set(holdings[d])
        for known in sorted(k for k in buys if k>d and k.to_period('M')==d.to_period('M') and k<days[-1]):
            if known not in holdings:continue
            active=risky(holdings[known],name)
            fresh=(set(active)&buys[known])-seen
            seen.update(holdings[known])
            if not fresh:continue
            trade=days[days.get_loc(known)+1]
            if trade.to_period('M')!=d.to_period('M') or trade in base.index:continue
            pick=amend(active,g,meta,[reg.a,reg.b],name)
            if len(pick)==2:
                proposals['INTRAMESE'][trade]=(ref,pick,known)
        traces.append(dict(market=name,date=d,trade=target,source='|'.join(source),a=ref.a,b=ref.b,
                           source_count=len(source),permitted=sum(t in meta.index for t in source),
                           exact=sum(t in (ref.a,ref.b) for t in source)))
    plans={'U108':base}
    audit=[]
    proposals['COMBINATA']={**proposals['SOSTITUTO'],**proposals['INTRAMESE']}
    for rule,proposed in proposals.items():
        updated=base.copy()
        if proposed:
            stamped=pd.DataFrame([dict(a=x[1][0][0],b=x[1][1][0]) for x in proposed.values()],index=list(proposed))
            confirms=dict(zip(stamped.index,market.reserve_confirm(name,stamped)))
            for trade,(ref,pick,known) in sorted(proposed.items()):
                before=updated.loc[:trade].iloc[-1]
                names=[x[0] for x in pick]
                if set(names)=={before.a,before.b}:continue
                allowed=check(ref,trade,names,op,cl,confirms[trade])
                audit.append(dict(market=name,method=rule,known=known,date=trade,before_a=before.a,before_b=before.b,
                            a=names[0],b=names[1],reason_a=pick[0][1],reason_b=pick[1][1],
                            loss_a=pick[0][2],loss_b=pick[1][2],executed=allowed is not None))
                if allowed is not None:
                    allowed.known=known
                    updated.loc[trade]=allowed
                    updated.sort_index(inplace=True)
        plans[rule]=updated
    return plans,pd.DataFrame(audit),pd.DataFrame(traces)


def run(name,cache,original_cache,inputs):
    end=market.LAST
    plans,audit,obs=build(name,cache,inputs,end)
    prefix,_,_=build(name,cache,inputs,CUT)
    if name=='USA':
        original=incumbent(name,original_cache,end)
        plans['SCELTE_CONGELATE']=original;prefix['SCELTE_CONGELATE']=original.loc[:CUT]
        plans['ARCHIVIO']=original;prefix['ARCHIVIO']=original.loc[:CUT]
    clock=rotations('selezione_regionale.csv',name).index
    module,engine=market.load_reentry(inputs);us=market.macro(inputs,cache)
    book=[];orders=[];stats=[];verification=[]
    for rule,plan in plans.items():
        pd.testing.assert_frame_equal(plan.loc[:CUT],prefix[rule],check_dtype=False)
        grid=original_cache if rule=='ARCHIVIO' else cache
        m=market.prepare(name,grid,us,plans=plan)
        assert m.reserve.target.eq(1).all()
        tapes,_=build_tapes(m)
        for bps,lag in [(15,0),(30,0),(15,1)]:
            tags=dict(market=name,method=rule,bps=bps,lag=lag)
            nav,log,ledger=simulate(m,tapes['CONTROLLO'],'CONTROLLO',bps,lag,0,module,engine)
            book.append(nav.rename('nav').rename_axis('date').reset_index().assign(**tags))
            for phase,s in [('full',nav),('pre2024',nav.loc[:clock[clock.year==2024][0]]),('dal2024',nav.loc[clock[clock.year==2024][0]:])]:
                stats.append(dict(**tags,phase=phase,**metrics(s,log,clock)))
            if (bps,lag)==(15,0):
                short=market.prepare(name,grid,us.loc[:CUT],end=CUT,plans=prefix[rule])
                st,_=build_tapes(short)
                small,_,_=simulate(short,st['CONTROLLO'],'CONTROLLO',bps,lag,0,module,engine)
                err=float((nav.loc[small.index]-small).abs().max())
                assert err<2e-6
                orders.append(log.assign(**tags))
                verification.append(dict(**tags,max_prefix_error=err,ledger_error=ledger['max_nav_error']))
            if rule=='ARCHIVIO' or (name!='USA' and rule=='U108'):
                filename='mensili_EU.csv.gz' if name=='EU' else f'pos_mensili_{name}.csv.gz'
                ref='OMOLOGHI' if name=='EU' else 'POSIZIONI'
                saved=pd.read_csv(PROJECT/'u108/risultati'/filename,parse_dates=['date']).query('method==@ref and bps==@bps and lag==@lag')
                np.testing.assert_allclose(nav.reindex(clock).pct_change().dropna().to_numpy(),saved.net,atol=2e-10,rtol=0)
    for fn,data in [('ordini',pd.concat(orders)),('metriche',pd.DataFrame(stats)),('nav',pd.concat(book)),
                    ('verifiche',pd.DataFrame(verification)),('scambi',audit),('diagnosi',obs)]:
        save(data,OUT/f'{fn}_{name}.csv.gz')
    print(name,pd.DataFrame(stats).query("phase=='full' and bps==15 and lag==0")[['method','cagr','maxdd']].to_string(index=False),flush=True)


if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('market',choices=market.MARKETS)
    for key in ['cache','original_cache','inputs']:a.add_argument(key,type=Path)
    p=a.parse_args();run(p.market,p.cache,p.original_cache,p.inputs)
