"""Confronti abbinati, concentrazione del vantaggio e verifica fuori finestra dei sostituti."""
from pathlib import Path
import argparse
import numpy as np
import pandas as pd
from prova import PROJECT,OUT,rotations,source_prices,market,save

METHODS=['SOSTITUTO','INTRAMESE','COMBINATA']


def growth(g,rule):
    return float(np.expm1(g[rule].sum()*365.2425/(g.end-g.date).dt.days.sum()))


def common_controls(mark,cache,inputs):
    log=pd.read_csv(OUT/f'scambi_{mark}.csv.gz',parse_dates=['date'])
    log=log[(log.method=='SOSTITUTO')&log.executed].sort_values('date')
    if log.empty:return []
    entries=[]
    for r in log.itertuples():
        for leg in ['a','b']:
            label=getattr(r,'reason_'+leg)
            if label.startswith('proxy_'):
                entries.append((r.date,label.removeprefix('proxy_'),getattr(r,leg)))
    with np.load(cache/(mark+'.npz')) as bars:
        dates=pd.DatetimeIndex(bars['dates'])
        local=pd.DataFrame(bars['close'],columns=bars['names'],index=dates)
    close=source_prices(mark,local,set(s for _,s,_ in entries)-set(local),inputs)
    ret=np.log(close).diff()
    cal=rotations('selezione_regionale.csv',mark).index
    if mark!='EU':
        cal=dates[dates.get_indexer(cal)+1]
    out=[]
    for day,src,dst in entries:
        after=cal[cal>day]
        if not len(after):continue
        end=min(market.LAST,after[0])
        r=ret.loc[(ret.index>=day)&(ret.index<end),[src,dst,market.BM[mark]]].copy()
        r.columns=['src','dst','bm'];r=r.dropna()
        if len(r)<5:continue
        err=(r.src-r.dst).pow(2).sum()
        bench=(r.src-r.bm).pow(2).sum()
        out.append(dict(market=mark,date=day,end=end,source=src,target=dst,n=len(r),
            proxy_sse=err,benchmark_sse=bench,beats_benchmark=err<bench))
    return out


def run(cache,inputs):
    annual=[];scenario=[];monthly=[];bootstrap={};diagnosis=[];coverage=[];source_check=[];common=[]
    for mark in ['USA','EU','TR']:
        cal=rotations('selezione_regionale.csv',mark).index
        navs=pd.read_csv(OUT/f'nav_{mark}.csv.gz',parse_dates=['date'])
        d=pd.read_csv(OUT/f'diagnosi_{mark}.csv.gz',parse_dates=['date','trade'])
        source_check.extend(common_controls(mark,cache,inputs))
        truth=pd.read_csv(PROJECT/f'u90/risultati/NAV_{mark}.csv.gz',parse_dates=['date']).query("method=='MOMENTUM_2020'")
        for (bps,lag),rows in navs.groupby(['bps','lag']):
            n=rows.pivot(index='date',columns='method',values='nav').reindex(cal)
            n['U90']=truth.query('bps==@bps and lag==@lag').set_index('date').nav.reindex(cal)
            assert n.notna().all().all() and len(n)==83
            g=np.log(n/n.shift()).iloc[1:].reset_index(drop=True)
            rules=list(g)
            g['date']=cal[:-1];g['end']=cal[1:]
            tags=dict(market=mark,bps=bps,lag=lag)
            monthly.append(g.assign(**tags))
            for rule in rules:
                counts=g.groupby(g.date.dt.year)[rule].count()
                cy=g.groupby(g.date.dt.year)[rule].sum()
                reference=g.groupby(g.date.dt.year).U108.sum()
                complete=counts[counts==12].index
                best=int(cy.loc[complete].idxmax())
                favorable=int((cy-reference).loc[complete].idxmax())
                diff=g[rule]-g.U108
                excluded=g.loc[diff.idxmax(),'date']
                choices={'tutto':pd.Series(True,index=g.index),'senza2025':g.date.dt.year.ne(2025),
                         'senza_miglior_anno':g.date.dt.year.ne(best),'senza_massimo_vantaggio_annuale':g.date.dt.year.ne(favorable),
                         'senza_mese_piu_favorevole':g.date.ne(excluded),'comune_v2':g.end<=pd.Timestamp('2026-07-01')}
                for label,idx in choices.items():
                    sub=g[idx]
                    scenario.append(dict(**tags,method=rule,scenario=label,
                        cagr=growth(sub,rule),u108=growth(sub,'U108'),u90=growth(sub,'U90'),
                        best_year=best,favorable_year=favorable,best_relative_month=excluded,months=len(sub)))
                for y,value in cy.items():
                    annual.append(dict(**tags,method=rule,year=y,months=counts[y],net=np.expm1(value)))
                if bps==15 and lag==0 and rule in METHODS:
                    bootstrap[(mark,rule)]=diff.to_numpy()
            if bps==15 and lag==0:
                joined=d.merge(g[['date','U90','U108','SOSTITUTO','INTRAMESE']],on='date',validate='one_to_one')
                joined['gap_log']=joined.U90-joined.U108
                joined['delta_sostituto_log']=joined.SOSTITUTO-joined.U108
                joined['delta_intramese_log']=joined.INTRAMESE-joined.U108
                diagnosis.append(joined)
    rgen=np.random.default_rng(1092026)
    count=12000
    keys=list(bootstrap)
    values=np.stack([bootstrap[k] for k in keys],axis=1)
    n=len(values);block=6
    ids=(rgen.integers(0,n,size=(count,(n+block-1)//block,1))+np.arange(block))%n
    draws=values[ids.reshape(count,-1)[:,:n]].mean(axis=1)-values.mean(axis=0)
    # Simultaneous basic intervals for the 3 rules x 3 markets, with synchronous blocks.
    sd=draws.std(axis=0,ddof=1); valid=sd>1e-14
    critical=np.quantile(np.max(np.abs(draws[:,valid]/sd[valid]),axis=1),.95)
    boot=[]
    for j,(mark,rule) in enumerate(keys):
        center=values[:,j].mean()
        boot.append(dict(market=mark,method=rule,n=n,mean_log_per_month=center,
            low=center-critical*sd[j],high=center+critical*sd[j],
            improved=int((values[:,j]>1e-10).sum()),worsened=int((values[:,j]<-1e-10).sum())))
    for fn,data in [('annuali',pd.DataFrame(annual)),('robustezza',pd.DataFrame(scenario)),('incertezza',pd.DataFrame(boot)),
                    ('mesi',pd.concat(monthly)),('attribuzione_mensile',pd.concat(diagnosis)),('tracking_successivo',pd.DataFrame(source_check))]:
        save(data,OUT/(fn+('.csv.gz' if fn in ('mesi','attribuzione_mensile') else '.csv')))


if __name__=='__main__':
    a=argparse.ArgumentParser()
    for key in ['cache','inputs']:a.add_argument(key,type=Path)
    p=a.parse_args();run(p.cache,p.inputs)
