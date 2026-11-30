"""Verifica degli archivi, ripetizione del fit su prefissi e confronto con le scelte TR U67."""
import argparse
import json
from dataclasses import replace
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import rankdata, spearmanr
from panieri import PROJECT, HERE, ranks, snapshot, standard_market, trade_republic
from studio import weekly, ranking, analog_forecast

OUT=HERE/'results'

def prefixes(m,book):
    checks=[]
    for stamp in ('2024-01','2026-07'):
        month=next(s for s in m.months if str(m.dates[s.entry].date()).startswith(stamp))
        entry=month.entry
        # Completely delete the signal date and all subsequent quotes before constructing the training examples.
        truncated=replace(m,dates=m.dates[:entry-1],execution=m.execution[:entry-1],
                          close=m.close[:entry-1],months=[s for s in m.months if s.entry<entry-1])
        ends, states, labels, grams, gradients=weekly(truncated)
        assert ends.max()<m.dates[entry-1]
        decision=replace(m,dates=m.dates[:entry],execution=m.execution[:entry],close=m.close[:entry])
        roster,state,x=snapshot(decision,month,entry-1)
        w=np.linalg.solve(grams.mean(axis=0)+.02*np.eye(x.shape[1]),gradients.mean(axis=0))
        pred=analog_forecast(states,labels,state,roster,month.groups[roster])
        ok=np.isfinite(month.native[roster]);ids=roster[ok]
        t,=np.flatnonzero(book['dates']==str(m.dates[entry].date()))
        for arm,values in [('ANALOGHI',pred),('GRUPPI',x@w)]:
            stages=ranking(month.native[ids],values[ok],m.families[ids])
            for suffix,(order,score) in zip(['GEN','FIN'],stages,strict=True):
                np.testing.assert_array_equal(book[arm+'_'+suffix][t,ids[order]],np.arange(1,len(ids)+1))
        checks.append(str(m.dates[entry].date()))
    return checks

def run(inputs=None,price_file=None):
    records=pd.concat([pd.read_csv(OUT/'MESI.csv'), pd.read_csv(OUT/'ADATTIVO_MESI.csv')],ignore_index=True)
    stats=pd.read_csv(OUT/'SINTESI.csv')
    fits=pd.read_csv(OUT/'FIT.csv')
    assert (fits.newest_label<fits.cutoff).all() and (fits.cutoff<=fits['asof']).all() and (fits['asof']<fits.date).all()
    hist=pd.read_csv(OUT/'ADATTIVO_SCELTA.csv')
    assert (hist.ultimo_esito<hist.cutoff).all() and (hist.mesi<=24).all()
    expected=pd.read_csv(PROJECT/'u67/results/ESITI.csv').query("modello=='BASE'").set_index(['data','ritardo'])
    qa={'mesi_per_paniere':34,'coppie_con_cluster_ripetuto':0,'confronti_U67':0,'ricalcoli_su_prefissi':{}}
    for market,g in records.groupby('market'):
        with np.load(OUT/f'RANGHI_{market}.npz') as raw:
            book=dict(raw)
        assert g.date.nunique()==34 and len(g)==34*2*6
        if inputs:
            m=trade_republic(price_file) if market=='TR' else standard_market(market,inputs)
            qa['ricalcoli_su_prefissi'][market]=prefixes(m,book)
        for t,stamp in enumerate(book['dates']):
            sub=g[g.date==stamp]
            reps=book['reps'][t]
            assert len(np.unique(reps[reps>=0]))==(reps>=0).sum()
            where={book['names'][r]:i for i,r in enumerate(reps) if r>=0}
            if inputs:
                month=next(s for s in m.months if str(m.dates[s.entry].date())==stamp)
            for row in sub.itertuples():
                y=book['pct'+str(row.lag)][t]
                if inputs:
                    ids=np.flatnonzero(reps>=0)
                    r=np.log(m.execution[month.end+row.lag,reps[ids]]/m.execution[month.entry+row.lag,reps[ids]])
                    np.testing.assert_allclose(ranks(r),y[ids],atol=5e-8,equal_nan=True)
                pair=[where[row.A],where[row.B]]
                groups=book['clusters'][t,pair]
                assert min(groups)>=0 and groups[0]!=groups[1] and groups.tolist()==[row.cluster_A,row.cluster_B]
                assert int((y[pair]>=.75).sum())==row.hit
                if row.model!='ADATTIVO':
                    order=book[row.model][t]; ids=np.flatnonzero(order>0)
                    np.testing.assert_array_equal(np.sort(order[ids]),np.arange(1,len(ids)+1))
                    mid=book['MID_'+row.model][t,ids]
                    val=spearmanr(mid,y[ids],nan_policy='omit').statistic
                    np.testing.assert_allclose(val,row.ic,atol=2e-7)
                if row.model=='BASE' and market=='TR':
                    previous=expected.loc[(stamp,row.lag)]
                    assert (previous.A,previous.B,previous.vincenti)==(row.A,row.B,row.hit)
                    qa['confronti_U67']+=1
        for (lag,model),block in g.groupby(['lag','model']):
            s=stats[(stats.period=='34_MESI')&(stats.market==market)&(stats.lag==lag)&(stats.model==model)].iloc[0]
            assert s.win==block.hit.sum() and s.slots==2*block.hit.count()
            np.testing.assert_allclose(s.ic,block.ic.mean(),atol=1e-9)
    qa['righe_mensili_controllate']=len(records)
    qa['esiti_mancanti_nelle_coppie']=int((~records.complete).sum())
    if not inputs and (OUT/'QA.json').exists():
        qa['ricalcoli_su_prefissi']=json.loads((OUT/'QA.json').read_text())['ricalcoli_su_prefissi']
    (OUT/'QA.json').write_text(json.dumps(qa,indent=2)+'\n')
    print(qa)
if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--inputs',type=Path)
    cli.add_argument('--tr-prezzi',type=Path)
    args=cli.parse_args()
    run(args.inputs,args.tr_prezzi)
