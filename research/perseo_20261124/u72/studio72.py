"""Confronti mensili su ticker, famiglie e date congelati U71."""
import argparse
from pathlib import Path
import sys
import numpy as np
import pandas as pd
from scipy.stats import spearmanr,rankdata
from modelli import percentile,design,experts,sample,fit,risk_leads,distances,combine

HERE=Path(__file__).resolve().parent
PROJECT=HERE.parent
sys.path.insert(0,str(PROJECT/'u71'))
from segnali import features,weekly_examples
from traiettorie import path_features
from panieri import standard_market,trade_republic,scegli_coppia,ranks

INPUT=PROJECT/'u71/results'
OUT=HERE/'results'
PREVIOUS=['RIF_BASE','RIF_U69','PERIODI_U69','SCENARI','ASIMMETRIA','CONSENSO','TRAIETTORIE']
MAIN=['RIF_U69','LISTA','REGIME','ROSA']
MENU=MAIN+['ALTO','BASSO']


def state(m,roster,k,ids,observed):
    path=path_features(m.close,k,roster.reps[ids]).reshape(3,3)
    return np.r_[observed,path[:,1],path[:,2]]


def histories(m):
    begins,ends,state69,y,x=weekly_examples(m)
    starts=np.array([s.entry for s in m.months])
    data=[];direction=[];states=[]
    for b,v,y0,s in zip(begins,x,y,state69,strict=True):
        i=m.dates.get_loc(b)
        roster=m.months[starts.searchsorted(i,side='right')-1]
        ids=np.flatnonzero(np.isfinite(v[:,0]))
        states.append(state(m,roster,i-1,ids,s))
        data.append(sample(design(v[ids]),y0[ids]))
        direction.append(risk_leads(v[ids,3],y0[ids]))
    return begins,ends,np.asarray(states),np.asarray(direction),data


def choose_expert(train,current):
    past=[r for r in train if r['all_complete']][-18:]
    if len(past)<8:
        return 'RIF_U69',len(past),[]
    near=np.argsort(distances(np.stack([v['state'] for v in past]),current),kind='stable')[:6]
    w=np.ones(len(past));w[near]=2
    count=w@np.array([v['hits'] for v in past])
    count[0]+=2
    return MAIN[int(np.argmax(count))],len(past),[past[i]['date'] for i in near]


def upper_bounds(pairs,groups,future):
    sizes=[len(v) for v in pairs]
    hits=[int((future[v]>=.75).sum()) for v in pairs]
    missing=[int(np.isnan(future[v]).sum()) for v in pairs]
    all_ids=np.unique(np.concatenate(pairs))
    certain=all_ids[future[all_ids]>=.75]
    possible=all_ids[(future[all_ids]>=.75)|~np.isfinite(future[all_ids])]
    def best(ids):
        if len(set(groups[all_ids]))<2:
            return 0
        return min(2,len(set(groups[ids])))
    return dict(menu=max(hits),menu_hi=max(a+b for a,b in zip(hits,missing,strict=True)),
                unione=best(certain),unione_hi=best(possible),nomi=len(all_ids),
                offerte=sum(n==2 for n in sizes))


def run_market(m,out):
    begins,ends,states,direction,weekly=histories(m)
    old=pd.read_csv(INPUT/f'MESI_{m.label}.csv.gz').query("model=='RIF_U69'").set_index(['date','lag'])
    with np.load(INPUT/f'RANK_{m.label}.npz') as z:
        orders=dict(z)
    np.testing.assert_array_equal(m.families,orders['families'])
    stamps=list(orders['dates']);test=[s for s in m.months if str(m.dates[s.entry].date()) in stamps]
    assert len(test)==82
    freeze=m.dates[next(s.entry for s in test if m.dates[s.entry].month==7 and m.dates[s.entry].year==2026)-1]
    memory=[];allrows=[];oracles=[];audit=[];coefs=[];neighbors=[];fullranks={}
    for t,month in enumerate(test):
        k=month.entry-1
        day=m.dates[month.entry];stamp=str(day.date());cut=min(freeze,m.dates[k])
        assert stamp==stamps[t] and cut<=m.dates[k]<day
        pool,market,x0=features(m,month,k)
        s=state(m,month,k,pool,market)
        ids=pool[orders['RIF_U69'][t,pool]>0]
        same=np.array_equal
        for key in PREVIOUS:
            assert same(np.flatnonzero(orders[key][t]>0),ids)
        loc=np.searchsorted(pool,ids);groups=month.groups[ids]
        x=design(x0[loc]);positions=np.column_stack([orders[key][t,ids] for key in PREVIOUS])
        base=-positions[:,1].astype(float);xm=experts(positions)
        n=ends.searchsorted(cut);start=max(0,n-104)
        assert ends[n-1]<cut and n>=8
        train=[r for r in memory if r['end']<cut]
        if t==0 or cut!=last_cut:
            w=fit(weekly[start:n])
            wreg=[]
            for mark in (0,1):
                subset=[weekly[j] for j in range(start,n) if direction[j]==mark]
                wreg.append(fit(subset) if len(subset)>=6 else w)
            meta_sample=train[-36:]
            wm=None
            if len(meta_sample)>=8:
                examples=[v[z] for v in meta_sample for z in ('global','short')]
                wm=fit(examples)
            for name,coef in zip(['LISTA','BASSO','ALTO','ROSA'],[w,*wreg,wm],strict=True):
                if coef is not None:
                    coefs.append(dict(market=m.label,cutoff=str(cut.date()),name=name,coefficients='|'.join(f'{v:.12g}' for v in coef)))
        last_cut=cut
        near=np.argsort(distances(states[start:n],s),kind='stable')[:32]+start
        p=(4+direction[near].sum())/(8+len(near))
        neighbors.extend(dict(market=m.label,date=stamp,begin=str(begins[j].date()),end=str(ends[j].date()),high=int(direction[j])) for j in near)
        low=percentile(x@wreg[0]);high=percentile(x@wreg[1])
        scores={'RIF_U69':base,'LISTA':combine(base,x@w),'BASSO':combine(base,low),'ALTO':combine(base,high),
                'REGIME':combine(base,(1-p)*low+p*high),'ROSA':base if wm is None else combine(base,xm@wm)}
        delegate,past_n,dates=choose_expert(train,s)
        scores['SCELTA']=scores[delegate]
        pairs={};rankings={}
        for name,value in scores.items():
            order=np.lexsort((m.families[ids],-value));rankings[name]=order
            if name=='RIF_U69' or (name=='ROSA' and wm is None) or (name=='SCELTA' and (delegate=='RIF_U69' or (delegate=='ROSA' and wm is None))):
                # RIF_U69 is persisted with the original threshold and cluster veto.
                r=old.loc[(stamp,0)]
                pair=[int(np.flatnonzero(m.names[month.reps[ids]]==v)[0]) for v in (r.a,r.b)] if r.active else []
            else:
                pair=scegli_coppia(order,value,groups)[0]
            pairs[name]=np.asarray(pair,dtype=int)
            if len(pair):
                assert len(pair)==2 and len(set(groups[pairs[name]]))==2 and np.min(groups[pairs[name]])>=0
            if name not in fullranks:
                fullranks[name]=np.zeros((len(test),len(m.families)),dtype=np.int16)
            fullranks[name][t,ids[order]]=np.arange(1,len(ids)+1)
        agree=len(pairs['SCELTA'])==2 and all(np.isin(pairs['SCELTA'],rankings[a][:10]).all() for a in MAIN if a!=delegate)
        audits=dict(market=m.label,date=stamp,signal=str(m.dates[k].date()),cutoff=str(cut.date()),
                    first_week=str(begins[start].date()),last_week_end=str(ends[n-1].date()),weeks=n-start,
                    high=int(direction[start:n].sum()),monthly_fits=len(meta_sample),last_month_end=str(train[-1]['end'].date()) if train else '',
                    gate_months=past_n,gate_analogues='|'.join(dates),delegate=delegate,p_high=p,agree=agree,scored=len(ids))
        audit.append(audits)
        # Ex-post join only after all ranks, model choices and pairs have been fixed.
        for lag in (0,1):
            gross=np.log(m.execution[month.end+lag,month.reps[pool]]/m.execution[month.entry+lag,month.reps[pool]])
            future_pool=ranks(gross);future=future_pool[loc];valid=np.isfinite(future)
            realized=risk_leads(x0[:,3],future_pool)
            oracle_name='ALTO' if realized else 'BASSO'
            base_stats=old.loc[(stamp,lag)]
            hit0=None;complete=True;previous_hits=[]
            for name,pair in pairs.items():
                target=future[pair];hit=int((target>=.75).sum())
                if name in MAIN:
                    if name=='RIF_U69':
                        hit0=hit;assert hit==base_stats.hit
                    complete=complete and (len(pair)==2 and np.isfinite(target).all())
                val=scores[name];is_base=(name=='RIF_U69' or name=='ROSA' and wm is None or
                                name=='SCELTA' and (delegate=='RIF_U69' or delegate=='ROSA' and wm is None))
                ic=base_stats.ic if is_base else spearmanr(val[valid],future[valid]).statistic
                top=future[rankings[name][:10]]
                a,b=(m.names[month.reps[ids[pair]]] if len(pair) else ('',''))
                allrows.append(dict(market=m.label,date=stamp,end=str(m.dates[month.end].date()),lag=lag,model=name,
                     a=a,b=b,cluster_a=groups[pair[0]] if len(pair) else -1,cluster_b=groups[pair[1]] if len(pair) else -1,
                     hit=hit,known=int(np.isfinite(target).sum()),bought=len(pair),pct_a=target[0] if len(pair) else np.nan,
                     pct_b=target[1] if len(pair) else np.nan,ic=ic,top10hit=int((top>=.75).sum()),top10known=int(np.isfinite(top).sum()),agree=agree))
            bounds=upper_bounds([pairs[name] for name in MENU],groups,future)
            real_pair=pairs[oracle_name];wrong_pair=pairs['BASSO' if realized else 'ALTO']
            oracles.append(dict(market=m.label,date=stamp,lag=lag,base=hit0,regime_true=realized,p_high=p,
                                segno=int((future[real_pair]>=.75).sum()),segno_hi=int(((future[real_pair]>=.75)|~np.isfinite(future[real_pair])).sum()),
                                opposto=int((future[wrong_pair]>=.75).sum()),**bounds))
            if lag==0:
                short=(positions<=20).any(axis=1)
                memory.append(dict(date=stamp,end=m.dates[month.end],state=s,all_complete=complete,
                                  hits=[int((future[pairs[a]]>=.75).sum()) for a in MAIN],
                                  **{'global':sample(xm,future),'short':sample(xm[short],future[short])}))
    np.savez_compressed(out/f'RANK_{m.label}.npz',dates=np.array(stamps),families=m.families.astype(str),**fullranks)
    return allrows,oracles,audit,coefs,neighbors


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--inputs',required=True,type=Path);cli.add_argument('--tr-prezzi',required=True,type=Path)
    cli.add_argument('--out',default=OUT,type=Path);cli.add_argument('--market',choices=['USA','EU','TR'])
    args=cli.parse_args();args.out.mkdir(parents=True,exist_ok=True)
    for name in ([args.market] if args.market else ['USA','EU','TR']):
        print(name,flush=True)
        m=trade_republic(args.tr_prezzi) if name=='TR' else standard_market(name,args.inputs)
        result=run_market(m,args.out)
        for label,rows in zip(['MESI','ORACOLO','FIT','PESI','ANALOGHI'],result,strict=True):
            pd.DataFrame(rows).to_csv(args.out/f'{label}_{name}.csv.gz',index=False,float_format='%.12g',
                                      compression={'method':'gzip','mtime':0})
