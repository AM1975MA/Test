"""Confronto con episodi distribuiti nel tempo e riproduzione su fonti troncate."""
from dataclasses import replace
from pathlib import Path
import argparse
import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from segnali import HERE,weekly_examples,features,scenarios,fit_tree
from panieri import standard_market,trade_republic,scegli_coppia,ranks
from traiettorie import path_features,forecast,score_episodes
from valuta71 import intervals


def check_market(m,out):
    begins,ends,states,y,hist=weekly_examples(m)
    monthly=pd.read_csv(out/f'MESI_{m.label}.csv.gz')
    subset=monthly[(monthly.model=='TRAIETTORIE')&(monthly.lag==0)].set_index('date')
    used=pd.read_csv(out/f'PRECEDENTI_{m.label}.csv.gz').query("model=='TRAIETTORIE'").set_index('date')
    rows=[];prefixes=[]
    for month in m.months:
        day=m.dates[month.entry];stamp=str(day.date())
        if stamp not in subset.index:
            continue
        row=subset.loc[stamp]
        k=month.entry-1;n=ends.searchsorted(pd.Timestamp(row.cutoff))
        ids,state,x=features(m,month,k)
        pool=ids.copy()
        ok=np.isfinite(month.native[ids])
        if ok.sum()<12:
            native=(x[:,1]+x[:,2])/2-.5
            ok[:]=True
        else:
            native=month.native[ids]
        ids=ids[ok];native=native[ok];x=x[ok];groups=month.groups[ids]
        episodes=used.loc[stamp]
        chosen=begins.get_indexer(pd.to_datetime(episodes.starts.split('|')))
        assert min(chosen)>=0 and max(chosen)<n
        # Construct time-spaced controls with exactly the same number of episodes,
        # all earlier than the cutoff and with non-overlapping outcome windows.
        catalog=[]
        for i in range(n):
            if not catalog or begins[i]>=ends[catalog[-1]]:
                catalog.append(i)
        assert len(catalog)>=len(chosen)
        pos=np.rint(np.linspace(0,len(catalog)-1,len(chosen))).astype(int)
        ordinary=np.array(catalog)[pos]
        assert len(np.unique(ordinary))==len(chosen)
        for tag,neighbors,weight in [('CONTROLLO',ordinary,np.ones(len(ordinary))),
                                     ('TRAIETTORIE',chosen,None)]:
            if weight is None:
                d=np.fromstring(episodes.distances,sep='|')
                weight=1/(1+d);weight/=weight.mean()
            pred=score_episodes(y[:n],ids,groups,neighbors,weight)
            score=.5*((ranks(native)-.5)+(ranks(pred)-.5))
            order=np.lexsort((m.families[ids],-score))
            pair,_=scegli_coppia(order,score,groups)
            selected=ids[list(pair)]; names=m.names[month.reps[selected]]
            if tag=='TRAIETTORIE':
                assert tuple(names)==(row.a,row.b)
            for lag in (0,1):
                p=np.full(len(m.families),np.nan)
                p[pool]=ranks(np.log(m.execution[month.end+lag,month.reps[pool]]/m.execution[month.entry+lag,month.reps[pool]]))
                valid=np.isfinite(p[ids])
                rows.append(dict(market=m.label,date=stamp,model=tag,lag=lag,episodes=len(neighbors),
                    a=names[0] if pair else '',b=names[1] if pair else '',hit=np.sum(p[selected]>=.75),
                    known=np.isfinite(p[selected]).sum(),ic=spearmanr(score[valid],p[ids][valid]).statistic))
        if stamp[:7] not in ('2020-01','2026-07'):
            continue
        cut=pd.Timestamp(row.cutoff);edge=m.dates.get_loc(cut)
        truncated=replace(m,dates=m.dates[:edge],close=m.close[:edge],execution=m.execution[:edge],months=[s for s in m.months if s.entry<edge])
        b,e,st,yy,xx=weekly_examples(truncated)
        np.testing.assert_array_equal(e,ends[:n]);np.testing.assert_array_equal(yy,y[:n])
        np.testing.assert_array_equal(xx,hist[:n])
        source=replace(m,dates=m.dates[:k+1],close=m.close[:k+1],execution=m.execution[:k+1])
        ids0,s0,x0=features(source,month,k)
        np.testing.assert_array_equal(ids0,pool);np.testing.assert_array_equal(x0[ok],x)
        sc,_=scenarios(xx,yy,st,ids,x)
        clf=fit_tree(xx,yy);pr=clf.predict_proba(x);asym=pr[:,2]-.25*pr[:,0]
        starts=np.array([v.entry for v in truncated.months])
        paths=[]
        for start,sample in zip(b,xx,strict=True):
            i=truncated.dates.get_loc(start)
            h=truncated.months[starts.searchsorted(i,side='right')-1]
            paths.append(path_features(truncated.close,i-1,h.reps[np.flatnonzero(np.isfinite(sample[:,0]))]))
        traj,jj,_=forecast(np.asarray(paths),path_features(source.close,k,month.reps[pool]),xx,x,yy,ids,b,e,groups)
        np.testing.assert_array_equal(jj,chosen)
        with np.load(out/f'RANK_{m.label}.npz') as saved:
            t,=np.flatnonzero(saved['dates']==stamp)
            for name,score in [('SCENARI',sc),('ASIMMETRIA',asym),('TRAIETTORIE',.5*((ranks(native)-.5)+(ranks(traj)-.5)))]:
                order=np.lexsort((m.families[ids],-score))
                np.testing.assert_array_equal(saved[name][t,ids[order]],np.arange(1,len(ids)+1),err_msg=f"{m.label} {stamp} {name}")
        prefixes.append(dict(market=m.label,date=stamp,mature=n,latest_label=str(e[-1].date()),verified_models=3))
    return rows,prefixes


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--inputs',required=True,type=Path)
    cli.add_argument('--tr-prezzi',required=True,type=Path)
    cli.add_argument('--out',default=HERE/'results',type=Path)
    a=cli.parse_args();rows=[];checks=[]
    for name in ('USA','EU','TR'):
        print(name,flush=True)
        m=trade_republic(a.tr_prezzi) if name=='TR' else standard_market(name,a.inputs)
        r,c=check_market(m,a.out);rows+=r;checks+=c
    df=pd.DataFrame(rows)
    df.to_csv(a.out/'CONTROLLO_DATE.csv.gz',index=False,float_format='%.10g',compression={'method':'gzip','mtime':0})
    totals=[]
    for (m,lag),g in df.groupby(['market','lag']):
        piv=g.pivot(index='date',columns='model',values='hit');diff=(piv.TRAIETTORIE-piv.CONTROLLO).to_numpy()/2.
        lo,hi=np.quantile(intervals(diff),[.025,.975])
        totals.append(dict(market=m,lag=lag,slots=2*len(piv),with_similarity=piv.TRAIETTORIE.sum(),
                           without_similarity=piv.CONTROLLO.sum(),delta=diff.mean(),lo=lo,hi=hi))
    pd.DataFrame(totals).to_csv(a.out/'CONTROLLO_SINTESI.csv',index=False,float_format='%.10g')
    pd.DataFrame(checks).to_csv(a.out/'VERIFICA_PREFISSI.csv',index=False)
