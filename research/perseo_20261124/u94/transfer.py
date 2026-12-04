"""Reconcile the historical account before projecting its lagged exposures into EU159."""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
from panel import PROJECT,OUT,BM
from bars import metadata
from ledger94 import feed,simulate,summary
from study import FIRST,LAST,CUT,DEVEND,CASES,Plan,save


def donor():
    root=PROJECT/'u90/risultati'
    where="method=='MOMENTUM_2020' and bps==15 and lag==0"
    journal=pd.read_csv(root/'ORDINI_EU.csv.gz',parse_dates=['date']).query(where)
    truth=pd.read_csv(root/'NAV_EU.csv.gz',parse_dates=['date']).query(where).set_index('date').nav.loc[:LAST]
    t=PROJECT/'u87_esecuzione'
    cut=pd.Timestamp('2026-07-01')
    history=pd.read_csv(t/'NASTRO_STORIA.csv.gz',parse_dates=['date']).query("market=='EU' and date<@cut")
    tail=pd.read_csv(t/'NASTRO_CODA_EU.csv.gz',parse_dates=['date']).query('date>=@cut')
    marks=pd.concat([history,tail]).pivot(index='date',columns='ticker',values='mark').reindex(truth.index)
    names=pd.Index(sorted(journal.ticker.unique()))
    marks=marks.reindex(columns=names).to_numpy()
    units=np.zeros(len(names));cash=10000.
    records=[];inc=[];est=[];last_values=None
    for i,day in enumerate(truth.index):
        prices=marks[i]
        assert np.isfinite(prices[units>1e-7]).all(),(day,names[(units>1e-7)&~np.isfinite(prices)])
        price=np.nan_to_num(prices)
        nav=cash+units@price
        est.append(nav)
        if i:
            pnl=units*(price-last_values)
            inc.append([day,*(pnl+intraday),-previous_fees])
        local=journal[journal.date==day]
        intraday=np.zeros(len(names))
        for r in local.itertuples():
            j=names.get_loc(r.ticker)
            quantity=r.signed_notional/r.price
            if r.kind=='STOP':
                intraday[j]-=quantity*(r.price-price[j])
            else:
                assert np.isclose(r.price,price[j],rtol=2e-8),r
            units[j]+=quantity
            cash-=r.signed_notional+r.fee
        units[abs(units)<1e-7]=0
        assert units.min()>-1e-7 and cash>-1e-4
        post=cash+units@price
        weights=units*price/post
        records.append((day, bool(len(local)), {t:float(weights[j]) for j,t in enumerate(names) if weights[j]>1e-8}))
        previous_fees=local.fee.sum()
        last_values=price
    err=float(max(abs(est-truth)))
    assert err<2e-4,err
    pnl=pd.DataFrame(inc,columns=['date',*names,'COSTI']).set_index('date')
    np.testing.assert_allclose(pnl.sum(axis=1),truth.diff().dropna(),rtol=0,atol=2e-4)
    cat=metadata('EU')
    by=pnl.T.groupby(['costi' if t=='COSTI' else ('ammessi' if t in cat.index else 'esclusi') for t in pnl]).sum().T
    out=[]
    for phase,path in [('full',truth),('dev',truth.loc[:DEVEND]),('confirm',truth.loc[CUT:])]:
        v=by.loc[path.index[1:]]
        total=path.iloc[-1]-path.iloc[0]
        for kind,s in v.items():
            out.append(dict(phase=phase,group=kind,attributed_eur=s.sum(),net_gain_eur=total,
                            share_gain=s.sum()/total,initial=path.iloc[0],max_nav_error=err))
    save(pd.DataFrame(out),OUT/'attribuzione_u90_eu.csv')
    detail=pnl.sum().rename('pnl').rename_axis('ticker').reset_index()
    detail['ammesso']=detail.ticker.isin(cat.index)
    save(detail,OUT/'contributi_u90_eu.csv')
    return records,truth


def projection(records,days,data,close):
    benchmark=BM['EU']
    cat=metadata('EU')
    clusters={day:g.set_index('ticker') for day,g in data.groupby('date')}
    valid_days=pd.DatetimeIndex(sorted(clusters))
    historical={r[0]:r[1:] for r in records}
    returns=np.log(close).diff()
    proposals=[];audit=[]
    for i,day in enumerate(days):
        if i==0:
            continue
        yesterday=days[i-1]
        if yesterday not in historical:
            continue
        changed,weights=historical[yesterday]
        if not changed and day not in clusters:
            continue
        stamp=valid_days[valid_days<=day][-1]
        g=clusters[stamp]
        bcid=int(g.bm_cluster.iloc[0])
        family_cluster=dict(zip(g.family,g.cluster))
        family_rep=dict(zip(g.family,g.index))
        family_cluster[cat.at[benchmark,'family']]=bcid
        candidates=list(g.index)
        last=returns.index.get_loc(day)
        hist=returns.iloc[max(0,last-126):last]
        if len(hist)==0:
            continue
        tracking={}
        for src in weights:
            if src in cat.index:
                continue
            x=hist[candidates]
            cov=x.corrwith(hist[src])
            h=len(hist)//2
            good=(x.iloc[:h].corrwith(hist[src].iloc[:h])>=.5)&(x.iloc[h:].corrwith(hist[src].iloc[h:])>=.5)
            dif=x.sub(hist[src],axis=0)
            rms=dif.pow(2).mean().pow(.5).where((dif.count()>=100)&good&cov.notna()).dropna()
            tracking[src]=rms.sort_values(kind='stable').index.tolist()
        for rule in ['LEGALE_CASSA','LEGALE_INDICE','LEGALE_TRACKING']:
            dest={};used=set();families=set()
            def allocate(seq,weight):
                for ticker in seq:
                    fam=cat.at[ticker,'family']
                    cid=family_cluster.get(fam)
                    if cid is None:
                        continue
                    if ticker in dest:
                        dest[ticker]+=weight
                        return ticker
                    if len(dest)<2 and fam not in families and cid not in used:
                        dest[ticker]=weight
                        used.add(cid);families.add(fam)
                        return ticker
                return ''
            for src,w in sorted(weights.items(),key=lambda x:(x[0] not in cat.index,-x[1],x[0])):
                if src in cat.index:
                    fam=cat.at[src,'family']
                    choices=[src] if src in candidates or src==benchmark else ([family_rep[fam]] if fam in family_rep else [])
                else:
                    choices=[] if rule=='LEGALE_CASSA' else ([benchmark] if rule=='LEGALE_INDICE' else tracking[src]+[benchmark])
                got=allocate(choices,w)
                audit.append(dict(date=day,known=yesterday,cluster_known=g.known.iloc[0],rule=rule,source=src,target=got,weight=w))
            assert sum(dest.values())<=1+1e-7 and len(used)==len(dest)==len(families)
            slots=list(dest.items())+[('',0.),('',0.)]
            proposals.append(Plan(day,rule,*slots[0],*slots[1]))
    return proposals,pd.DataFrame(audit)


def run(cache,inputs):
    hist,truth=donor()
    data=pd.read_pickle(cache/'EU.pkl')
    op,cl=feed('EU',cache,inputs)
    plans,audit=projection(hist,truth.index,data,cl)
    horizon=pd.Timestamp('2024-06-14')
    pre,_=projection([r for r in hist if r[0]<=horizon],truth.loc[:horizon].index,
                     pd.read_pickle(cache/'EU_prefix.pkl'),cl.loc[:horizon])
    assert [r for r in plans if r.date<=horizon]==pre
    save(audit,OUT/'trasferimento_scelte.csv.gz')
    assert (audit.known<audit.date).all() and (audit.cluster_known<audit.date).all()
    stats=[];navs=[];logs=[]
    for rule in sorted(set(r.method for r in plans)):
        for bps,lag in CASES:
            nav,orders,blocked=simulate(op,cl,[r for r in plans if r.method==rule],FIRST,LAST,bps,lag,record=True)
            tags=dict(method=rule,bps=bps,lag=lag)
            navs.append(nav.rename('nav').rename_axis('date').reset_index().assign(**tags))
            if (bps,lag)==(15,0):
                logs.append(orders.assign(**tags))
            for phase,series in [('full',nav),('dev',nav.loc[:DEVEND]),('confirm',nav.loc[CUT:])]:
                stats.append(dict(**tags,phase=phase,blocked_run=blocked,**summary(series,orders)))
    save(pd.DataFrame(stats),OUT/'trasferimento_conti.csv')
    save(pd.concat(navs).pivot(index=['bps','lag','date'],columns='method',values='nav').reset_index(),OUT/'trasferimento_nav.csv.gz')
    save(pd.concat(logs),OUT/'trasferimento_ordini.csv.gz')


if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('cache',type=Path);a.add_argument('inputs',type=Path)
    p=a.parse_args();run(p.cache,p.inputs)
