"""Verifiche su prezzi, fonti troncate e coppie dei due stadi di addestramento."""
import argparse
from dataclasses import replace
from itertools import combinations
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import rankdata
from studio72 import OUT,INPUT,MENU,MAIN,trade_republic,standard_market,histories,features,ranks,fit,choose_expert,state
from primi_due import samples,weekly_examples


def read(out,tag,name):
    return pd.read_csv(out/f'{tag}_{name}.csv.gz')


def verify(m,out):
    base=read(out,'MESI',m.label)
    allrows=pd.concat([base,read(out,'RICOMBINA',m.label),read(out,'PRIMI',m.label),read(out,'FINALE',m.label)],ignore_index=True)
    ref=allrows[allrows.model=='RIF_U69'].sort_values(['lag','date'])
    old=read(INPUT,'MESI',m.label).rename(columns={'observed':'known'}).query("model=='RIF_U69'").sort_values(['lag','date'])
    for c in ('a','b','hit','known','date','ic'):
        if c=='ic':
            np.testing.assert_allclose(ref[c],old[c],atol=1.e-10,equal_nan=True)
        else:
            assert ref[c].to_list()==old[c].to_list()
    fitlog=read(out,'FIT',m.label).set_index('date')
    neighbors=read(out,'ANALOGHI',m.label)
    coeff=read(out,'PESI',m.label).set_index(['cutoff','name'])
    ctr=read(out,'PESI_PRIMI',m.label).set_index('cutoff')
    ballots=read(out,'NOMINATI',m.label)
    rosa_fit=read(out,'FIT_ROSA',m.label).set_index('date')
    bounds=read(out,'ORACOLO',m.label).set_index(['date','lag'])
    literal=read(out,'OBIETTIVI',m.label)
    extreme=read(out,'ESTREMI',m.label).query("model=='PRIMI_DUE'")
    fine=read(out,'FINALE',m.label)
    first_two=pd.concat([literal,extreme,fine]).set_index(['date','lag','model'])
    breadth=read(out,'AMPIEZZA',m.label).set_index(['date','lag','method','objective'])
    files=[np.load(out/f'{key}_{m.label}.npz') for key in ('RANK','RANK_PRIMI','RANK_ROSA','RANK_FINALE')]
    timestamps=list(files[0]['dates'])
    checks=[];past=[];prefixes=0
    assert len(fitlog)==82 and fitlog.cutoff.nunique()==79
    for month in m.months:
        day=m.dates[month.entry];stamp=str(day.date());k=month.entry-1
        if stamp not in fitlog.index:
            continue
        row=fitlog.loc[stamp];cut=row.cutoff
        assert cut<=row.signal<stamp and row.last_week_end<cut
        prior=[v for v in past if v['end']<pd.Timestamp(cut)]
        assert row.monthly_fits==min(36,len(prior))
        assert rosa_fit.loc[stamp,'mature']==min(48,len(prior))
        near=neighbors[neighbors.date==stamp]
        assert len(near)==min(row.weeks,32) and (near.end<cut).all() and (near.begin<near.end).all()
        assert np.isclose(row.p_high,(4+near.high.sum())/(8+len(near)))
        pool,native,_=features(m,month,k);id_by_name=dict(zip(m.names[month.reps[pool]],pool,strict=True))
        s=state(m,month,k,pool,native);chosen,periods,ng=choose_expert(prior,s)
        assert chosen==row.delegate and periods==row.gate_months and '|'.join(ng)==str(row.gate_analogues if pd.notna(row.gate_analogues) else '')
        for lag in (0,1):
            monthrows=allrows[(allrows.date==stamp)&(allrows.lag==lag)].set_index('model')
            future=np.full(len(m.families),np.nan)
            future[pool]=ranks(np.log(m.execution[month.end+lag,month.reps[pool]]/m.execution[month.entry+lag,month.reps[pool]]))
            rank_abs=np.full(len(future),np.nan);observed=np.isfinite(future)
            rank_abs[observed]=rankdata(-future[observed],method='min')
            pairs={};t=timestamps.index(stamp)
            for tag,book in [('RIF_U69',files[0]),('PRIMI_DUE',files[1])]:
                ranks_now=book[tag][t];ordered=np.flatnonzero(ranks_now>0);ordered=ordered[np.argsort(ranks_now[ordered])]
                for key,success in [('PRIMI2',rank_abs<=2),('QUARTILE',future>=.75)]:
                    saved=breadth.loc[(stamp,lag,tag,key)]
                    for width in (10,20,50,100):
                        names=ordered[:width];names=names[month.groups[names]>=0]
                        v=0 if len(set(month.groups[names]))<2 else min(2,len(set(month.groups[names[success[names]]])))
                        assert v==int(saved.k1<=width)+int(saved.k2<=width)
            for name,r in monthrows.iterrows():
                p=[id_by_name[v] for v in [r.a,r.b] if pd.notna(v)]
                pairs[name]=p
                assert len(set(p))==len(p)==r.bought and len(p) in (0,2)
                if p:
                    g=month.groups[p]
                    assert min(g)>=0 and g[0]!=g[1] and [r.cluster_a,r.cluster_b]==g.tolist()
                assert int((future[p]>=.75).sum())==r.hit and int(np.isfinite(future[p]).sum())==r.known
                assert int((rank_abs[p]<=2).sum())==first_two.loc[(stamp,lag,name),'strict2']
                if name=='FINALE100':
                    assert r.cutoff==cut and r.mature==min(48,len(prior))
                    if pd.notna(r.last_end):
                        assert r.last_end<cut
                    best=files[-1]['FINALE100'][t]
                    assert max(best[p])<=100
                    continue
                if p:
                    np.testing.assert_allclose(future[p],[r.pct_a,r.pct_b],equal_nan=True,atol=1e-10)
            assert pairs['SCELTA']==pairs[chosen]
            union=set(f for n in MENU for f in pairs[n])
            candidates=[p for p in combinations(union,2) if month.groups[p[0]]!=month.groups[p[1]]]
            assert set(pairs['RICOMBINA']).issubset(union)
            report=bounds.loc[(stamp,lag)]
            for optimistic,tag in [(False,''),(True,'_hi')]:
                def count(p):
                    v=future[list(p)]
                    return int(((v>=.75)|(optimistic & np.isnan(v))).sum())
                assert max(count(pairs[n]) for n in MENU)==report['menu'+tag]
                assert max([0]+[count(p) for p in candidates])==report['unione'+tag]
            if lag==0:
                by_name=ballots[ballots.date==stamp]
                assert set(by_name.ticker)=={m.names[month.reps[f]] for f in union}
                for item in by_name.itertuples():
                    f=id_by_name[item.ticker]
                    labels=[r['future'][f] for r in prior[-24:]]
                    assert np.isclose(item.prior,(2+np.sum(np.array(labels)>=.75))/(8+np.isfinite(labels).sum()))
                pm=dict(date=stamp,end=m.dates[month.end],state=s,all_complete=all(monthrows.loc[n,'known']==2 for n in MAIN),
                        hits=[monthrows.loc[n,'hit'] for n in MAIN],future=future)
        past.append(pm)
        if stamp[:7] not in ('2020-01','2026-07'):
            continue
        edge=m.dates.get_loc(pd.Timestamp(cut))
        truncated=replace(m,dates=m.dates[:edge],close=m.close[:edge],execution=m.execution[:edge],months=[s for s in m.months if s.entry<edge])
        _,ends,_,direction,rows=histories(truncated);rows=rows[-104:];direction=direction[-104:]
        assert str(ends[-1].date())==row.last_week_end
        w=fit(rows);fitted={'LISTA':w}
        for name,flag in [('ALTO',1),('BASSO',0)]:
            subs=[r for r,l in zip(rows,direction,strict=True) if l==flag]
            fitted[name]=fit(subs) if len(subs)>=6 else w
        for name,weights in fitted.items():
            np.testing.assert_allclose(weights,np.fromstring(coeff.loc[(cut,name),'coefficients'],sep='|'),atol=2e-8)
        _,_,_,yy,xx=weekly_examples(truncated);w=fit(samples(xx[-104:],yy[-104:]))
        np.testing.assert_allclose(w,np.fromstring(ctr.loc[cut,'coefficients'],sep='|'),atol=2e-8)
        prefixes+=1
        checks.append(dict(market=m.label,date=stamp,cutoff=cut,mature_weeks=len(rows),last_label=str(ends[-1].date()),verified_models=4))
    assert prefixes==2
    return checks,dict(market=m.label,months=len(fitlog),model_rows=len(allrows),mature_cutoffs=fitlog.cutoff.nunique(),
                    monthly_models=rosa_fit.dropna(subset=['coefficients']).cutoff.nunique(),monthly_fit_rosalista=coeff.reset_index().query("name=='ROSA'").cutoff.nunique(),
                    physical_prefix_checks=prefixes*4,oracle_rows=len(bounds),neighbour_records=len(neighbors))


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--inputs',required=True,type=Path);cli.add_argument('--tr-prezzi',required=True,type=Path)
    cli.add_argument('--out',default=OUT,type=Path)
    a=cli.parse_args();summ=[];prefix=[]
    for name in ('USA','EU','TR'):
        print(name,flush=True)
        rows,s=verify(trade_republic(a.tr_prezzi) if name=='TR' else standard_market(name,a.inputs),a.out)
        summ.append(s);prefix.extend(rows)
    pd.DataFrame(summ).to_csv(a.out/'VERIFICA.csv',index=False)
    pd.DataFrame(prefix).to_csv(a.out/'VERIFICA_PREFISSI.csv',index=False)
