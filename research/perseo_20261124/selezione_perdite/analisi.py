"""Statistiche appaiate per mercati, filtri ed episodi disponibili prima dell'ordine."""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from episodi import market, rotations, save
from previsioni import load_episodes


def simultaneous(matrix,labels):
    n=len(matrix)
    rng=np.random.default_rng(20261206)
    starts=rng.integers(n,size=(12000,(n+5)//6))
    idx=((starts[:,:,None]+np.arange(6))%n).reshape(len(starts),-1)[:,:n]
    samples=matrix[idx].mean(axis=1)
    mean=matrix.mean(axis=0)
    se=samples.std(axis=0,ddof=1)
    stat=np.divide(samples-mean,se,out=np.zeros_like(samples),where=se>1e-14)
    cutoff=np.quantile(np.abs(stat).max(axis=1),.95)
    return pd.DataFrame([dict(market=m,rule=a,other=b,monthly_log=v,low=v-cutoff*s,high=v+cutoff*s,
                              blocks=6,months=n,replicates=12000,critical=cutoff)
                         for (m,a,b),v,s in zip(labels,mean,se)])


def diagnose(out):
    d=load_episodes(out,'full')
    preds=pd.read_csv(out/'previsioni_full.csv',parse_dates=['date','last_end'])
    p=preds.merge(d,on=['market','date'],validate='many_to_one')
    stats=[]; extremes=[]
    for (m,rule),all_rows in p.groupby(['market','method']):
        g=all_rows[all_rows.formed & all_rows.y.notna()]
        denied=g[~g.accept]; buy=g[g.accept]
        positive=denied[denied.y>0]
        negative=denied[denied.y<0]
        for group,label in [(positive,'guadagno_perso'),(negative,'perdita_evitata')]:
            if len(group):
                row=group.loc[group.y.abs().idxmax()]
                extremes.append(dict(market=m,method=rule,category=label,date=row.date,
                                     old=row.old,new=row.new,pred=row.value,y=row.y))
        share=g.local_share
        stats.append(dict(market=m,method=rule,proposals=len(all_rows),mature=all_rows.y.notna().sum(),
                          formed=all_rows.formed.sum(),formed_mature=len(g),first=g.date.min(),
                          accepted_all=all_rows.accept.sum(),accepted_mature=len(buy),accepted_win=(buy.y>0).sum(),
                          blocked_wins=len(positive),blocked_losses=len(negative),blocked_zeros=(denied.y==0).sum(),
                          avoided=-negative.y.sum(),missed=positive.y.sum(),isolated_accepted=buy.y.sum(),
                          actual_mean=g.y.mean(),pred_mean=g.value.mean(),low_pred=g.value.min(),high_pred=g.value.max(),
                          rank_ic=spearmanr(g.value,g.y).statistic if g.value.nunique()>1 else np.nan,
                          prob=g.p_win.mean(),observed=(g.y>0).mean(),brier=((g.p_win-(g.y>0))**2).mean(),
                          mse=((g.y-g.value)**2).mean(),local_weight_mean=share.mean(),local_weight_max=share.max()))
    save(pd.DataFrame(stats),out/'diagnosi.csv')
    save(pd.DataFrame(extremes),out/'estremi.csv')
    save(p,out/'decisioni_con_esiti.csv.gz')


def run(out):
    diagnose(out)
    monthly=[];stats=[];without=[];checks=[]
    for name in market.MARKETS:
        clock=rotations('selezione_regionale.csv',name).index
        def combined(stem,dates=None):
            return pd.concat([pd.read_csv(out/f'{stem}_{suffix}{name}.csv.gz',parse_dates=dates)
                              for suffix in ('','conferma_','rosa_')],ignore_index=True)
        df=combined('nav',['date'])
        stats.append(combined('conti'))
        checks.append(combined('verifiche'))
        for (fee,lag,rule),g in df.groupby(['bps','lag','method']):
            nav=g.set_index('date').nav
            curve=nav.reindex(clock)
            assert len(curve)==83 and curve.notna().all()
            r=np.diff(np.log(curve))
            valid=clock[:-1].year!=2025
            year=np.diff(clock.to_numpy())[valid].sum()/np.timedelta64(1,'D')/365.2425
            tags=dict(market=name,method=rule,bps=fee,lag=lag)
            monthly.append(pd.DataFrame(dict(date=clock[:-1],end=clock[1:],log_net=r)).assign(**tags))
            without.append(dict(**tags,months=valid.sum(),cagr=np.expm1(r[valid].sum()/year)))
    monthly=pd.concat(monthly)
    df=monthly.query('bps==15 and lag==0').copy()
    df['month']=df.date.dt.to_period('M')
    wide=df.pivot(index='month',columns=['market','method'],values='log_net')
    contrasts=[('FILTRO',a) for a in ('U109','SETTORI','MEDIA','SETTORI_DOPO')]
    ext=[('GERARCHICO',a) for a in ('U109','SETTORI_DOPO','LOCALE')]+[('LOCALE','U109')]
    timing=[('CONFERMA5',a) for a in ('U109','ATTESA5','SETTORI')]
    for label,pairs in [('9',contrasts[:3]),('12',contrasts),('24',contrasts+ext),('9_conferma',timing),('33',contrasts+ext+timing),('3_rosa',[('ROSA','U109')]),('36',contrasts+ext+timing+[('ROSA','U109')])]:
        keys=[(m,a,b) for m in market.MARKETS for a,b in pairs]
        matrix=np.stack([wide[m,a]-wide[m,b] for m,a,b in keys],axis=1)
        save(simultaneous(matrix,keys),out/f'intervalli_{label}.csv')
    for f,d in [('sintesi.csv',pd.concat(stats)),('stress_anni.csv',pd.DataFrame(without)),
                ('verifiche.csv',pd.concat(checks)),('mensili.csv.gz',monthly)]:
        save(d,out/f)


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('out',type=Path)
    run(p.parse_args().out)
