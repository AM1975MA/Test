"""Riaddestramento locale sulla coda estrema e massimi ex post compatibili."""
from pathlib import Path
import argparse
import numpy as np
import pandas as pd
from scipy.stats import rankdata,spearmanr
from studio72 import OUT,MENU,standard_market,trade_republic,features,ranks,weekly_examples,design,fit,scegli_coppia


def samples(xx,yy):
    result=[]
    for x,y in zip(xx,yy,strict=True):
        ok=np.isfinite(y);p=y[ok].astype(float)
        # min rank treats joint second as second even when more than two names tie.
        best=rankdata(-p,method='min')<=2
        q=.8*best/best.sum()+.2*p/p.sum()
        result.append((design(x[ok]),q))
    return result


def feasible(ids,groups,match):
    good=ids[groups[ids]>=0]
    if len(np.unique(groups[good]))<2:
        return 0
    return min(2,len(np.unique(groups[good[match[good]]])))



def minimum_width(order,groups,qualifies):
    """Primo prefisso idoneo a realizzare uno o due centri con il veto."""
    first_by_group={};winner_by_group={}
    for k,i in enumerate(order,1):
        g=groups[i]
        if g<0:
            continue
        first_by_group.setdefault(g,k)
        if qualifies[i]:
            winner_by_group.setdefault(g,k)
    if len(first_by_group)<2:
        return np.nan,np.nan
    can_buy_two=sorted(first_by_group.values())[1]
    widths=sorted(winner_by_group.values())
    return tuple(max(can_buy_two,widths[j]) if j<len(widths) else np.nan for j in (0,1))

def run(m,out):
    base=pd.read_csv(out/f'MESI_{m.label}.csv.gz')
    audits=pd.read_csv(out/f'FIT_{m.label}.csv.gz').set_index('date')
    inp=np.load(out/f'RANK_{m.label}.npz');ranks_out=np.zeros_like(inp['RIF_U69'])
    _,ends,_,yy,xx=weekly_examples(m);train=samples(xx,yy)
    rows=[];obj=[];coefs=[];widths=[];dates=list(inp['dates']);last_cut=None
    for month in m.months:
        day=m.dates[month.entry];stamp=str(day.date())
        if stamp not in dates:
            continue
        t=dates.index(stamp);cut=pd.Timestamp(audits.loc[stamp,'cutoff']);n=ends.searchsorted(cut)
        if cut!=last_cut:
            w=fit(train[max(0,n-104):n])
            coefs.append(dict(market=m.label,cutoff=str(cut.date()),coefficients='|'.join(f'{v:.12g}' for v in w)))
        last_cut=cut
        pool,_,x=features(m,month,month.entry-1)
        ids=np.flatnonzero(inp['RIF_U69'][t]>0)
        s=design(x[np.searchsorted(pool,ids)])@w
        order=np.lexsort((m.families[ids],-s))
        # Centering the score leaves its ordering invariant while the veto can require positive scores.
        s-=np.median(s)
        pair=ids[np.array(scegli_coppia(order,s,month.groups[ids])[0],int)]
        ranks_out[t,ids[order]]=np.arange(1,len(ids)+1)
        nom=base[(base.date==stamp)&(base.lag==0)&base.model.isin(MENU)]
        offer=ids[np.isin(m.names[month.reps[ids]],nom[['a','b']].values.ravel())]
        for lag in (0,1):
            gross=np.log(m.execution[month.end+lag,month.reps[pool]]/m.execution[month.entry+lag,month.reps[pool]])
            future=np.full(len(m.families),np.nan);future[pool]=ranks(gross)
            ok=np.isfinite(gross);absrank=np.full(len(future),np.nan);absrank[pool[ok]]=rankdata(-gross[ok],method='min')
            target=future[pair];valid=np.isfinite(future[ids]);top=future[ids[order[:10]]]
            a,b=(m.names[month.reps[pair]] if len(pair) else ('',''))
            rows.append(dict(market=m.label,date=stamp,end=str(m.dates[month.end].date()),lag=lag,model='PRIMI_DUE',
                         a=a,b=b,cluster_a=month.groups[pair[0]] if len(pair) else -1,cluster_b=month.groups[pair[1]] if len(pair) else -1,
                         hit=int((target>=.75).sum()),known=int(np.isfinite(target).sum()),bought=len(pair),
                         pct_a=target[0] if len(pair) else np.nan,pct_b=target[1] if len(pair) else np.nan,
                         ic=spearmanr(s[valid],future[ids][valid]).statistic,top10hit=int((top>=.75).sum()),top10known=int(np.isfinite(top).sum())))
            native=ids[np.argsort(inp['RIF_U69'][t,ids])]
            for method,ordering in [('RIF_U69',native),('PRIMI_DUE',ids[order])]:
                for objective,match in [('PRIMI2',absrank<=2),('QUARTILE',future>=.75)]:
                    k1,k2=minimum_width(ordering,month.groups,match)
                    widths.append(dict(market=m.label,date=stamp,lag=lag,method=method,objective=objective,k1=k1,k2=k2,
                                       scored=len(ordering)))
            for key,scope in [('PRIMI_DUE',pair),('UNIONE_EXPOST',offer),('PANIERE_EXPOST',pool)]:
                def count(match):
                    return int(match[pair].sum()) if key=='PRIMI_DUE' else feasible(scope,month.groups,match)
                obj.append(dict(market=m.label,date=stamp,lag=lag,model=key,strict2=count(absrank<=2),
                         first=count(absrank==1),topdecile=count(future>=.9),quartile=count(future>=.75),
                         known=int(np.isfinite(target).sum()) if key=='PRIMI_DUE' else np.nan,n_observed=int(ok.sum())))
    np.savez_compressed(out/f'RANK_PRIMI_{m.label}.npz',dates=inp['dates'],families=inp['families'],PRIMI_DUE=ranks_out)
    for name,data in [('PRIMI',rows),('ESTREMI',obj),('PESI_PRIMI',coefs),('AMPIEZZA',widths)]:
        pd.DataFrame(data).to_csv(out/f'{name}_{m.label}.csv.gz',index=False,float_format='%.12g',
                                  compression={'method':'gzip','mtime':0})


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--inputs',required=True,type=Path);cli.add_argument('--tr-prezzi',required=True,type=Path)
    cli.add_argument('--out',default=OUT,type=Path)
    a=cli.parse_args()
    for name in ('USA','EU','TR'):
        print(name,flush=True)
        run(trade_republic(a.tr_prezzi) if name=='TR' else standard_market(name,a.inputs),a.out)
