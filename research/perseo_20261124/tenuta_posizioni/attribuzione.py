"""Diagnosi complementare delle frizioni: stesso stato, costi azzerati nel solo episodio."""
from pathlib import Path
import sys
import numpy as np
import pandas as pd
from dati import OUT,MARKETS,market
from esperimento import build
from motore import checkpoint_engine,raw,move

def matched_fees(name,sources):
    m,t,table=build(name,'full')
    module,_=market.load_reentry(sources)
    engine=checkpoint_engine(module)
    q=m.q.copy();q['_review_dates']=set(table.k);q['_checkpoints']={}
    features=module.Inputs(q,market.BM[name])
    def control():return module.Controller('SHOCK_DEPTH',features)
    def keep(day,*args):return t[day].copy()
    raw(q,engine,keep,15,control())
    ticks=pd.Index(q['tickers']);records=[]
    labels=pd.read_csv(OUT/f'episodi_full_{name}.csv',parse_dates=['start','end','evaldate']).dropna(subset=['delta'])
    for (day,end,evalday),group in labels.groupby(['start','end','evaldate']):
        k,stop,e=m.days.get_indexer([day,end,evalday])
        fork=dict(m.q,_start=k,_end=e,_snapshot=q['_checkpoints'][k])
        ordinary=raw(fork,engine,keep,0,control(),ticket=0.)
        for r in group.itertuples():
            j=ticks.get_loc(r.ticker);d=ticks.get_loc(r.dest)
            window=move(t[k:stop].T,j,d).T
            def hook(idx,*args):return window[idx-k].copy() if k<=idx<stop else t[idx].copy()
            alt=raw(fork,engine,hook,0,control(),ticket=0.)
            records.append(dict(market=name,start=day,ticker=r.ticker,action=r.action,dest=r.dest,weight=r.weight,
                                delta=r.delta,senza_costi=np.log(alt/ordinary)))
    pd.DataFrame(records).to_csv(OUT/f'frizioni_{name}.csv.gz',index=False)

def summary():
    d=pd.read_csv(OUT/'previsioni_full.csv',parse_dates=['start'])
    diagnose=[];path=[];cohorts={};eff=[]
    yrs=(market.LAST-market.FIRST).days/365.2425
    for name in MARKETS:
        fees=pd.read_csv(OUT/f'frizioni_{name}.csv.gz',parse_dates=['start'])
        z=d[d.market.eq(name)&d.pred.notna()&d.delta.notna()].merge(fees.drop(columns=['weight','delta']),on=['market','start','ticker','action','dest'],validate='one_to_one')
        for action,g in z.groupby('action'):
            pos=g[g.pred>0]
            diagnose.append(dict(market=name,action=action,n=len(g),n_netto_positivo=g.delta.gt(0).sum(),
                n_lordo_positivo=g.senza_costi.gt(0).sum(),n_lordo_positivo_netto_non_positivo=((g.senza_costi>0)&(g.delta<=0)).sum(),
                delta_netto_medio=g.delta.mean(),delta_lordo_medio=g.senza_costi.mean(),costo_medio=(g.senza_costi-g.delta).mean(),
                correlazione=g.pred.corr(g.delta/g.weight,method='spearman'),senza_margine=len(pos),
                delta_senza_margine=pos.delta.mean(),superano_margine=g.score.gt(0).sum()))
        nav=pd.read_csv(OUT/f'nav_{name}.csv.gz',parse_dates=['date']).query('fee==15 and lag==0').pivot(index='date',columns='rule',values='nav')
        rate=np.log(nav).diff().dropna()
        # First differences are opening-to-opening, labelled by their ending date.
        for rule in ['CASSA','RIF','ENTRAMBI']:
            r=rate[rule];b=rate.U109
            avoid=(-b).clip(lower=0).sum()-(-r).clip(lower=0).sum()
            miss=b.clip(lower=0).sum()-r.clip(lower=0).sum()
            assert np.isclose(avoid-miss,(r-b).sum())
            path.append(dict(market=name,rule=rule,perdite_evitate_log=avoid,rialzi_persi_log=miss,
                      vantaggio_log=avoid-miss,annuo_evitate=avoid/yrs,annuo_persi=miss/yrs,
                      differenza_finale=nav[rule].iloc[-1]-nav.U109.iloc[-1]))
            from dati import rotations
            clock=rotations('selezione_regionale.csv',name).index
            delta=np.log(nav[rule].reindex(clock)/nav.U109.reindex(clock)).diff().dropna()
            cohorts[name,rule]=delta.to_numpy()
        orders=pd.read_csv(OUT/f'ordini_{name}.csv.gz',parse_dates=['date'])
        for rule,g in orders.groupby('rule'):
            oo=g[g.date<market.LAST]
            eff.append(dict(market=name,rule=rule,ordini=len(oo),commissioni=oo.fee.sum()))
    vals=np.stack(list(cohorts.values()),axis=1)
    rng=np.random.default_rng(20261206);n=len(vals)
    idx=(rng.integers(0,n,(12000,(n+5)//6,1))+np.arange(6))%n
    draw=vals[idx.reshape(12000,-1)[:,:n]].mean(axis=1)-vals.mean(axis=0)
    sd=draw.std(axis=0,ddof=1);ok=sd>1e-14
    critical=np.quantile(abs(draw[:,ok]/sd[ok]).max(axis=1),.95) if ok.any() else 0
    bounds=[dict(market=key[0],rule=key[1],mesi=n,delta_log_mensile=vals[:,j].mean(),low=vals[:,j].mean()-critical*sd[j],
                 high=vals[:,j].mean()+critical*sd[j],differenze_non_nulle=(abs(vals[:,j])>1e-12).sum()) for j,key in enumerate(cohorts)]
    for fn,records in [('diagnosi',diagnose),('attribuzione',path),('esecuzione',eff),('incertezza',bounds)]:
        pd.DataFrame(records).to_csv(OUT/f'{fn}.csv',index=False)
if __name__=='__main__':
    if len(sys.argv)>1:matched_fees(sys.argv[1],Path(sys.argv[2]))
    else:summary()
