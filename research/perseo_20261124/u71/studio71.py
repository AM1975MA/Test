"""Punteggi e coppie mensili senza dati successivi al segnale."""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from segnali import HERE,PROJECT,features,weekly_examples,scenarios,fit_tree
from panieri import standard_market,trade_republic,snapshot,ranks,scegli_coppia
from studio import weekly,analog_forecast,ranking
from traiettorie import path_features,forecast

MODELS=['RIF_BASE','RIF_U69','PERIODI_U69','SCENARI','ASIMMETRIA','CONSENSO','TRAIETTORIE']
OUT=HERE/'results'

def qscore(s):
    return ranks(s)-.5

def measure(m,month,ids,rules,outcomes,meta):
    rows=[];oracles=[]
    groups=month.groups[ids]
    for model,(order,s) in rules.items():
        pair,why=scegli_coppia(order,s,groups)
        pair=np.array(pair,dtype=int);selected=ids[pair]
        if len(pair):
            assert groups[pair[0]]>=0 and groups[pair[0]]!=groups[pair[1]]
            assert month.reps[selected[0]]!=month.reps[selected[1]]
        for lag,target in enumerate(outcomes):
            pct=target[selected]
            valid=np.isfinite(pct)
            observed=np.isfinite(target[ids])
            assert observed.sum()>=8
            rows.append(dict(**meta,model=model,lag=lag,active=len(pair)==2,reason=why,
                a=m.names[month.reps[selected[0]]] if len(pair) else '',
                b=m.names[month.reps[selected[1]]] if len(pair) else '',
                family_a=m.families[selected[0]] if len(pair) else '',family_b=m.families[selected[1]] if len(pair) else '',
                cluster_a=groups[pair[0]] if len(pair) else -1,cluster_b=groups[pair[1]] if len(pair) else -1,
                pct_a=pct[0] if len(pair) else np.nan,pct_b=pct[1] if len(pair) else np.nan,
                observed=int(valid.sum()),missing=int(len(pair)-valid.sum()),hit=int(np.sum(pct>=.75)),
                ic=spearmanr(s[observed],target[ids][observed]).statistic))
        if model=='RIF_U69':
            for n in (5,10,20):
                take=order[:n]
                for optimistic in (False,True):
                    p=outcomes[0][ids[take]];g=groups[take]
                    win=(p>=.75)|(optimistic&~np.isfinite(p))
                    maxhit=min(2,len(set(g[win&(g>=0)]))) if len(set(g[g>=0]))>=2 else 0
                    oracles.append(dict(market=m.label,date=meta['date'],top=n,optimistic=optimistic,maxhit=maxhit))
    return rows,oracles


def run_market(m,out):
    begins,ends,states,y,hist=weekly_examples(m)
    e69,s69,y69,gram,gradient=weekly(m)
    np.testing.assert_array_equal(ends,e69);np.testing.assert_array_equal(y,y69)
    starts=np.array([v.entry for v in m.months])
    paths=[]
    for bdate,history in zip(begins,hist,strict=True):
        entry=m.dates.get_loc(bdate)
        roster=m.months[starts.searchsorted(entry,side='right')-1]
        cols=np.flatnonzero(np.isfinite(history[:,0]))
        paths.append(path_features(m.close,entry-1,roster.reps[cols]))
    paths=np.asarray(paths)
    freeze=m.dates[next(s.entry for s in m.months if str(m.dates[s.entry])[:7]=='2026-07')-1]
    test=[s for s in m.months if '2020-01'<=str(m.dates[s.entry])[:7]<='2026-10']
    assert len(test)==82
    rows=[];oracle=[];similar=[];quarter=None
    shape=(len(test),len(m.families))
    packed={name:np.zeros(shape,dtype=np.int16) for name in MODELS}
    for t,month in enumerate(test):
        k=month.entry-1
        day=m.dates[month.entry];cut=min(m.dates[k],freeze);n=ends.searchsorted(cut)
        assert n>=8 and ends[n-1]<cut<=m.dates[k]<day
        ids,state,local=features(m,month,k)
        pool=ids.copy()
        ids69,state69,x69=snapshot(m,month,k)
        np.testing.assert_array_equal(ids,ids69)
        native=month.native[ids];eligible=np.isfinite(native)
        fallback=eligible.sum()<12
        if fallback:
            native=(local[:,1]+local[:,2])/2-.5
            eligible=np.ones(len(ids),dtype=bool)
        else:
            assert month.score_date<day
        if fallback or n<104:
            period=native[eligible].copy();prior=period.copy()
        else:
            aft=analog_forecast(s69[:n],y69[:n],state69,ids,month.groups[ids])
            period=ranking(native[eligible],aft[eligible],m.families[ids[eligible]])[0][1]
            if m.label=='TR':
                prior=period.copy()
            elif m.label=='EU':
                w=np.linalg.solve(gram[:n].mean(axis=0)+.02*np.eye(x69.shape[1]),gradient[:n].mean(axis=0))
                prior=ranking(native[eligible],(x69@w)[eligible],m.families[ids[eligible]])[0][1]
            else:
                prior=native[eligible].copy()
        ids=ids[eligible];x=local[eligible];native=native[eligible]
        sc,neighbors=scenarios(hist[:n],y[:n],states[:n],ids,x)
        q=min(day,pd.Timestamp('2026-07-01')).to_period('Q')
        if q!=quarter:
            fit_n=n; tree=fit_tree(hist[:fit_n],y[:fit_n]);quarter=q
        pr=tree.predict_proba(x)
        asym=pr[:,2]-.25*pr[:,0]
        mix=.5*qscore(prior)+.25*qscore(sc)+.25*qscore(asym)
        route,route_idx,route_dist=forecast(paths[:n],path_features(m.close,k,month.reps[pool]),
            hist[:n],local[eligible],y[:n],ids,begins[:n],ends[:n],month.groups[ids])
        combined_route=.5*(qscore(native)+qscore(route))
        scores=dict(RIF_BASE=native,RIF_U69=prior,PERIODI_U69=period,SCENARI=qscore(sc),ASIMMETRIA=qscore(asym),CONSENSO=mix,TRAIETTORIE=combined_route)
        rules={key:(np.lexsort((m.families[ids],-s)),s) for key,s in scores.items()}
        for name,(order,score) in rules.items():
            packed[name][t,ids[order]]=np.arange(1,len(ids)+1)
        common_dist=(((s69[:n]-state69)/np.maximum(s69[:n].std(axis=0),1e-8))**2).sum(axis=1)
        pair,_=scegli_coppia(*rules['SCENARI'],month.groups[ids])
        for name,ii,dates in [('PERIODI_U69',None,np.argsort(common_dist,kind='stable')[:40])] + [
                              ('SCENARI',i,neighbors[i][neighbors[i]>=0]) for i in pair]:
            if name=='PERIODI_U69' and (fallback or n<104):
                continue
            assert np.all(ends[dates]<cut)
            similar.append(dict(market=m.label,date=day.date(),model=name,ticker=m.names[month.reps[ids[ii]]] if ii is not None else '',
                                n=len(dates),starts='|'.join(begins[dates].strftime('%Y-%m-%d')),
                                ends='|'.join(ends[dates].strftime('%Y-%m-%d'))))
        similar.append(dict(market=m.label,date=day.date(),model='TRAIETTORIE',ticker='',n=len(route_idx),
                           starts='|'.join(begins[route_idx].strftime('%Y-%m-%d')),
                           ends='|'.join(ends[route_idx].strftime('%Y-%m-%d')),distances='|'.join(f'{v:.8f}' for v in route_dist)))
        meta=dict(market=m.label,date=str(day.date()),end=str(m.dates[month.end].date()),signal=str(m.dates[k].date()),
                  cutoff=str(cut.date()),mature=n,last_label=str(ends[n-1].date()),tree_last_label=str(ends[fit_n-1].date()),
                  fallback=fallback,periods_active=not fallback and n>=104,eligible=len(ids),families=len(pool))
        outcomes=[]
        for lag in (0,1):
            r=np.log(m.execution[month.end+lag,month.reps[pool]]/m.execution[month.entry+lag,month.reps[pool]])
            pct=np.full(len(m.families),np.nan);pct[pool]=ranks(r);outcomes.append(pct)
        records,upper=measure(m,month,ids,rules,outcomes,meta)
        rows.extend(records);oracle.extend(upper)
    np.savez_compressed(out/f'RANK_{m.label}.npz',dates=np.array([str(m.dates[s.entry].date()) for s in test]),
                        families=m.families.astype(str),**packed)
    return rows,oracle,similar


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--inputs',required=True,type=Path)
    cli.add_argument('--tr-prezzi',required=True,type=Path)
    cli.add_argument('--out',default=OUT,type=Path)
    args=cli.parse_args();args.out.mkdir(exist_ok=True,parents=True)
    for market in ('USA','EU','TR'):
        print(market,flush=True)
        m=trade_republic(args.tr_prezzi) if market=='TR' else standard_market(market,args.inputs)
        rows,upper,similar=run_market(m,args.out)
        for fname,data in [('MESI',rows),('ORACOLO',upper),('PRECEDENTI',similar)]:
            pd.DataFrame(data).to_csv(args.out/f'{fname}_{market}.csv.gz',index=False,float_format='%.12g',
                compression={'method':'gzip','mtime':0})
