"""Secondo stadio entro i cento candidati pubblicati dal primo modello di coda."""
from pathlib import Path
import argparse
import numpy as np
import pandas as pd
from scipy.stats import rankdata,spearmanr
from studio72 import OUT,MENU,features,fit,trade_republic,standard_market,scegli_coppia,ranks
from sintesi72 import resampling


def run(m,out):
    ordinary=np.load(out/f'RANK_{m.label}.npz');extreme=np.load(out/f'RANK_PRIMI_{m.label}.npz')
    table=pd.read_csv(out/f'PRIMI_{m.label}.csv.gz')
    fitlog=pd.read_csv(out/f'FIT_{m.label}.csv.gz').set_index('date')
    dates=list(ordinary['dates']);history=[];records=[];coefs=[];previous=None
    full=np.zeros_like(extreme['PRIMI_DUE'])
    for month in m.months:
        day=m.dates[month.entry];stamp=str(day.date());k=month.entry-1
        if stamp not in dates:
            continue
        t=dates.index(stamp);cut=pd.Timestamp(fitlog.loc[stamp,'cutoff'])
        pool,_,_=features(m,month,k);pos=extreme['PRIMI_DUE'][t]
        ids=np.flatnonzero(pos>0);original=ids[np.argsort(pos[ids])];nom=original[:100]
        positions=np.column_stack([pos[nom]]+[ordinary[n][t,nom] for n in MENU])
        past=[r for r in history if r['end']<cut][-48:]
        freq25=np.full(len(nom),.25);relative=np.zeros(len(nom))
        if past:
            last=past[-24:]
            quarter=np.stack([r['y'][nom] for r in last])
            hits=np.stack([r['best'][nom] for r in last])
            observed=np.isfinite(quarter)
            base=np.mean([2/r['n'] for r in last]);n=observed.sum(axis=0)
            freq25=(2+(quarter>=.75).sum(axis=0))/(8+n)
            relative=np.log((8*base+(hits&observed).sum(axis=0))/(8+n)/base)
        x=np.column_stack([1-(rankdata(positions,axis=0)-.5)/len(nom),1/np.sqrt(positions),freq25,relative])
        if cut!=previous:
            w=fit([r['sample'] for r in past]) if len(past)>=8 else None
            if w is not None:
                coefs.append(dict(market=m.label,cutoff=str(cut.date()),mature=len(past),last=str(past[-1]['end'].date()),
                                  coefficients='|'.join(f'{v:.12g}' for v in w)))
        previous=cut
        if w is None:
            ordered=original
            r=table[(table.date==stamp)&(table.lag==0)].iloc[0]
            pair=[f for name in [r.a,r.b] for f in ids if m.names[month.reps[f]]==name]
        else:
            score=rankdata(x@w)+rankdata(-pos[nom])
            ordered=np.r_[nom[np.lexsort((m.families[nom],-score))],original[len(nom):]]
            overall=len(ordered)/2+.5-np.arange(1,len(ordered)+1)
            where=scegli_coppia(np.arange(len(ordered)),overall,month.groups[ordered])[0]
            pair=ordered[np.array(where,int)].tolist()
        full[t,ordered]=np.arange(1,len(ids)+1)
        for lag in (0,1):
            gross=np.log(m.execution[month.end+lag,month.reps[pool]]/m.execution[month.entry+lag,month.reps[pool]])
            future=np.full(len(m.families),np.nan);future[pool]=ranks(gross);ok=np.isfinite(gross)
            best=np.zeros(len(future),dtype=bool);best[pool[ok]]=rankdata(-gross[ok],method='min')<=2
            rr=table[(table.date==stamp)&(table.lag==lag)].iloc[0]
            valid=np.isfinite(future[ids]);target=future[pair]
            ic=spearmanr(-full[t,ids][valid],future[ids][valid]).statistic if w is not None else rr.ic
            a,b=m.names[month.reps[pair]] if len(pair) else ('','')
            records.append(dict(market=m.label,date=stamp,end=str(m.dates[month.end].date()),lag=lag,model='FINALE100',
                                a=a,b=b,cluster_a=month.groups[pair[0]] if pair else -1,cluster_b=month.groups[pair[1]] if pair else -1,
                                known=np.isfinite(target).sum(),bought=len(pair),hit=(target>=.75).sum(),strict2=best[pair].sum(),
                                ic=ic,last_end=str(past[-1]['end'].date()) if past else '',cutoff=str(cut.date()),mature=len(past)))
            if lag==0:
                okx=np.isfinite(future[nom]);y=future[nom][okx];win=best[nom][okx]
                item=None
                if len(y)>=4:
                    q=y/y.sum()
                    if win.any():
                        q=.2*q+.8*win/win.sum()
                    item=(x[okx],q)
                history.append(dict(end=m.dates[month.end],y=future,best=best,n=int(ok.sum()),sample=item))
    np.savez_compressed(out/f'RANK_FINALE_{m.label}.npz',dates=dates,families=m.families.astype(str),FINALE100=full)
    for tag,data in [('FINALE',records),('PESI_FINALE',coefs)]:
        pd.DataFrame(data).to_csv(out/f'{tag}_{m.label}.csv.gz',index=False,float_format='%.12g',
                                  compression={'method':'gzip','mtime':0})
    return pd.DataFrame(records)


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--inputs',required=True,type=Path);cli.add_argument('--tr-prezzi',required=True,type=Path)
    cli.add_argument('--out',default=OUT,type=Path)
    arg=cli.parse_args();rows=[];idx=resampling(82)
    for m in ['USA','EU','TR']:
        print(m,flush=True)
        a=run(trade_republic(arg.tr_prezzi) if m=='TR' else standard_market(m,arg.inputs),arg.out)
        old=pd.read_csv(arg.out/f'ESTREMI_{m}.csv.gz').query("model=='PRIMI_DUE'")
        for lag in [0,1]:
            g=a[a.lag==lag].sort_values('date');p=old[old.lag==lag].sort_values('date')
            assert g.date.tolist()==p.date.tolist()
            assert (g.known<=2).all() and (g.bought==2).all() and (g.cluster_a!=g.cluster_b).all()
            d=(g.strict2.values-p.strict2.values)/2;ci=np.quantile(d[idx].mean(axis=1),[.025,.975])
            rows.append(dict(market=m,lag=lag,slots=2*len(g),first_stage=p.strict2.sum(),second_stage=g.strict2.sum(),
                             quartile=g.hit.sum(),known=g.known.sum(),ic=g.ic.mean(),delta=d.mean(),paired_lo=ci[0],paired_hi=ci[1]))
    pd.DataFrame(rows).to_csv(arg.out/'FINALE100_SINTESI.csv',index=False,float_format='%.10g')
