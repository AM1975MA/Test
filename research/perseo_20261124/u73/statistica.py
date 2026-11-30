"""Confronti appaiati e controllo della qualità delle probabilità per gruppo."""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score
from studio import U72,OUT,MODELS
from sintesi72 import periods,resampling

MARKETS=('USA','EU','TR')
PRIMARY=(('ESTERO2','U72'),('ESTERO','LOCALE'),('ESTERO2','ESTERO'))


def run(out):
    sums=[];cov=[];pairs={};quality=[];cover=[];changes=[];examples=[]
    for m in MARKETS:
        frame=pd.read_csv(out/f'MESI_{m}.csv.gz')
        base=pd.read_csv(U72/f'MESI_{m}.csv.gz').query("model=='RIF_U69'")
        objectives=pd.read_csv(U72/f'OBIETTIVI_{m}.csv.gz').query("model=='RIF_U69'")
        base=base.merge(objectives[['date','lag','strict2']],on=['date','lag'],validate='one_to_one')
        frame=pd.concat([frame,base],ignore_index=True)
        for lag in (0,1):
            on=frame[frame.lag==lag]
            for period,data in periods(on):
                for name,g in data.groupby('model'):
                    slots=2*len(g)
                    sums.append(dict(market=m,lag=lag,period=period,model=name,slots=slots,known=g.known.sum(),
                          strict2=g.strict2.sum(),hit=g.hit.sum(),strict_rate=g.strict2.sum()/slots,quartile_rate=g.hit.sum()/slots,
                          optimistic_strict=(g.strict2.sum()+slots-g.known.sum())/slots,
                          optimistic_quartile=(g.hit.sum()+slots-g.known.sum())/slots,spearman=g.ic.mean(),
                          group_contains_top2=g.groups_with_winner.sum(min_count=1),challenger=g.challenger.sum(min_count=1)))
            for model,ref in (*PRIMARY,('ANALOGHI','ESTERO2'),('LOCALE2','LOCALE'),('ESTERO2','RIF_U69'),('ESTERO','U72')):
                new=on[on.model==model].set_index('date').sort_index();old=on[on.model==ref].set_index('date').sort_index()
                assert new.index.equals(old.index) and len(old)==82
                for metric in ('strict2','hit','ic'):
                    v=(new[metric]-old[metric]).values/(1 if metric=='ic' else 2)
                    pairs[lag,m,model,ref,metric]=v
                changed=[];different_groups=[]
                for date in old.index:
                    cn=new.loc[date];co=old.loc[date]
                    changed.append({cn.a,cn.b}!={co.a,co.b})
                    different_groups.append({cn.cluster_a,cn.cluster_b}!={co.cluster_a,co.cluster_b})
                changes.append(dict(market=m,lag=lag,model=model,reference=ref,changed_pairs=sum(changed),
                     changed_groups=sum(different_groups),months_wins=(new.strict2>old.strict2).sum(),months_losses=(new.strict2<old.strict2).sum(),
                     months_ties=(new.strict2==old.strict2).sum()))
        cc=pd.read_csv(out/f'COPERTURA_{m}.csv.gz')
        cov.extend(cc.groupby(['market','lag','model','covered','candidates'])[['slots','known','strict2','hit']].sum().reset_index().to_dict('records'))
        ft=pd.read_csv(out/f'FIT_{m}.csv.gz');cover.append(dict(market=m,dates=len(ft),active=ft.active.sum(),
                     fits=ft[ft.active].cutoff.nunique(),groups=ft.groups.sum(),paired_groups=ft.groups_with_two.sum(),
                     groups_external=ft.groups_foreign.sum(),group_coverage=ft.groups_foreign.sum()/ft.groups.sum(),
                     family_coverage=ft.source_votes.sum()/ft.all_families.sum(),votes=ft.source_votes.sum()))
        prob=pd.read_csv(out/f'GRUPPI_{m}.csv.gz')
        for (day,nc),groups in prob.groupby(['date','n_candidates']):
            for model in ['DIM','LOCALE','ESTERO','ANALOGHI']:
                for target,col in [('abs','p2'),('q','pq')]:
                    g=groups.dropna(subset=[model+'_'+col,'y_'+target])
                    if g.empty:
                        continue
                    y=g['y_'+target];p=g[model+'_'+col]
                    quality.append(dict(market=m,date=day,model=model,target=target,n_candidates=nc,n=len(y),positive=y.sum(),
                           prob=p.mean(),rate=y.mean(),brier=((y-p)**2).mean(),average_precision=average_precision_score(y,p) if y.sum()>0 else np.nan))
        analog=pd.read_csv(out/f'PRECEDENTI_{m}.csv.gz')
        for (date,source),g in analog.groupby(['date','source']):
            row=g.sort_values(['distance','historic']).iloc[0].to_dict()
            examples.append(row)
    index=resampling(82);intervals=[]
    primary_keys=[k for k in pairs if k[0]==0 and (k[2],k[3]) in PRIMARY]
    assert len(primary_keys)==27
    sets=[primary_keys,[k for k in pairs if k not in primary_keys]]
    for keys in sets:
        sims=np.stack([np.nanmean(pairs[k][index],axis=1) for k in keys],axis=1)
        means=np.array([np.nanmean(pairs[k]) for k in keys]);sd=sims.std(axis=0,ddof=1)
        q=np.quantile(np.max(np.abs(np.divide(sims-means,sd,out=np.zeros_like(sims),where=sd>0)),axis=1),.95)
        for i,k in enumerate(keys):
            lo,hi=np.quantile(sims[:,i],[.025,.975])
            main=keys is primary_keys
            intervals.append(dict(lag=k[0],market=k[1],model=k[2],reference=k[3],metric=k[4],delta=means[i],lo=lo,hi=hi,
                 sim_lo=means[i]-q*sd[i] if main else np.nan,sim_hi=means[i]+q*sd[i] if main else np.nan,
                 simultaneous_comparisons=27 if main else 0))
    for filename,rows in [('SINTESI',sums),('INTERVALLI',intervals),('SCAMBI',changes),('COPERTURA_FONTI',cover),
                          ('ESITI_PER_COPERTURA',cov),('PROBABILITA',quality),('ANALOGO_PIU_VICINO',examples)]:
        pd.DataFrame(rows).to_csv(out/(filename+'.csv'),index=False,float_format='%.10g')


if __name__=='__main__':
    cli=argparse.ArgumentParser();cli.add_argument('--out',type=Path,default=OUT);run(cli.parse_args().out)
