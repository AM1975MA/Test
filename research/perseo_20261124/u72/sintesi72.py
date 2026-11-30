"""Statistiche appaiate nel calendario comune e limiti retrospettivi."""
from pathlib import Path
import numpy as np
import pandas as pd

OUT=Path(__file__).resolve().parent/'results'
MARKETS=('USA','EU','TR')
PRIMARY=('LISTA','REGIME','ROSA','SCELTA')
FOLLOW=('RICOMBINA','VOTI')


def resampling(n):
    rng=np.random.default_rng(7201)
    starts=rng.integers(n,size=(10000,(n+5)//6))
    return ((starts[:,:,None]+np.arange(6))%n).reshape(10000,-1)[:,:n]


def periods(d):
    y=d.date.str[:4]
    yield 'TUTTO',d
    yield '2020-23',d[y<'2024']
    yield '2024-26',d[y>='2024']
    yield 'LUG-OTT26',d[d.date>='2026-07']
    for yr in sorted(set(y)):
        yield yr,d[y==yr]


def min_switches(base,limit,target):
    add=np.maximum(0,(limit-base).to_numpy())
    path=base.sum()+np.r_[0,np.cumsum(np.sort(add)[::-1])]
    ok=np.flatnonzero(path>=target)
    return int(ok[0]) if len(ok) else np.nan


def measure(d):
    models=d.model.unique()
    ref=d[d.model=='RIF_U69'].set_index('date').sort_index()
    out=[]
    for name in models:
        a=d[d.model==name].set_index('date').sort_index()
        assert a.index.equals(ref.index)
        n=2*len(a);k=a.hit.sum();known=a.known.sum();bought=a.bought.sum()
        out.append(dict(model=name,slots=n,hit=k,bought=bought,known=known,accuracy=k/n,
            observed=k/known if known else np.nan,optimistic=(k+bought-known)/n,
            months_any=(a.hit>=1).sum(),months_both=(a.hit==2).sum(),ic=a.ic.mean(),
            top10=a.top10hit.sum()/a.top10known.sum(),delta=(k-ref.hit.sum())/n,delta_ic=(a.ic-ref.ic).mean(),
            gap70=max(0,int(np.floor(.7*n+1e-8))+1-k),gap80=max(0,int(np.ceil(.8*n))-k)))
    return out


def save(name,rows):
    pd.DataFrame(rows).to_csv(OUT/name,index=False,float_format='%.10g')


def main():
    summary=[];oracle=[];stats=[];conditional=[];targets=[];gains=[];panels={};tail_panels={};width_table=[]
    for m in MARKETS:
        df=pd.concat([pd.read_csv(OUT/f'{tag}_{m}.csv.gz') for tag in ('MESI','RICOMBINA','PRIMI')],ignore_index=True)
        oracles=pd.read_csv(OUT/f'ORACOLO_{m}.csv.gz')
        obj=pd.concat([pd.read_csv(OUT/f'{tag}_{m}.csv.gz') for tag in ('OBIETTIVI','ESTREMI')],ignore_index=True)
        fit=pd.read_csv(OUT/f'FIT_{m}.csv.gz')
        width=pd.read_csv(OUT/f'AMPIEZZA_{m}.csv.gz')
        for (lag,method,target),g in width.groupby(['lag','method','objective']):
            thresholds=np.sort(g[['k1','k2']].values.ravel())
            n=len(thresholds)
            width_table.append(dict(market=m,lag=lag,method=method,objective=target,
                    slots=n,minimum_width_over70=thresholds[int(.7*n+1e-8)],
                    minimum_width_80=thresholds[int(np.ceil(.8*n))-1],
                    max10=(thresholds<=10).sum(),max20=(thresholds<=20).sum(),
                    max50=(thresholds<=50).sum(),max100=(thresholds<=100).sum(),
                    max_all=np.isfinite(thresholds).sum()))
        literal0=obj[obj.lag==0].pivot(index='date',columns='model',values='strict2')
        for name in (*PRIMARY,*FOLLOW,'ALTO','BASSO','PRIMI_DUE'):
            tail_panels[m,name]=(literal0[name]-literal0.RIF_U69).values/2.
        for lag in (0,1):
            for period,data in periods(df[df.lag==lag]):
                summary.extend(dict(market=m,lag=lag,period=period,**row) for row in measure(data))
            for period,a in periods(oracles[oracles.lag==lag]):
                n=2*len(a);sg=a.regime_true==(a.p_high>=.5)
                for key in ('segno','menu','unione'):
                    limit=a[key]
                    oracle.append(dict(market=m,lag=lag,period=period,oracle=key,slots=n,base=a.base.sum(),
                         hit=limit.sum(),high=a[key+'_hi'].sum(),accuracy=limit.sum()/n,signal_correct=sg.mean(),
                         mean_nominees=a.nomi.mean(),months_better=(limit>a.base).sum(),
                         switches70=min_switches(a.base,limit,int(.7*n+1e-8)+1) if key!='segno' else np.nan,
                         switches80=min_switches(a.base,limit,int(np.ceil(.8*n))) if key!='segno' else np.nan))
            for name,g in obj[obj.lag==lag].groupby('model'):
                targets.append(dict(market=m,lag=lag,model=name,n=2*len(g),
                        best_two=g.strict2.sum(),very_best=g['first'].sum(),best_decile=g.topdecile.sum(),
                        known=g.known.sum(min_count=1),mean_observable=g.n_observed.mean()))
            choice=df[(df.model=='SCELTA')&(df.lag==lag)].set_index('date')
            for yes in (True,False):
                a=choice[choice.agree==yes];ns=2*len(a)
                conditional.append(dict(market=m,lag=lag,agreement=yes,months=len(a),calendar_months=len(choice),
                        coverage=len(a)/len(choice),wins=a.hit.sum(),known=a.known.sum(),
                        accuracy=a.hit.sum()/ns if ns else np.nan,observed=a.hit.sum()/a.known.sum() if a.known.sum() else np.nan))
            if lag:
                continue
            all0=df[df.lag==0]
            ref=all0[all0.model=='RIF_U69'].sort_values('date')
            for key in (*PRIMARY,*FOLLOW,'ALTO','BASSO','PRIMI_DUE'):
                a=all0[all0.model==key].sort_values('date')
                assert a.date.str[:7].tolist()==ref.date.str[:7].tolist()
                for metric,v0,v1 in [('precisione',ref.hit.to_numpy()/2,a.hit.to_numpy()/2),('spearman',ref.ic.to_numpy(),a.ic.to_numpy())]:
                    panels[m,key,metric]=v1-v0
            combined=all0[all0.model=='RICOMBINA'].sort_values('date')
            ora=oracles[oracles.lag==0].sort_values('date')
            for _,r in combined.iterrows():
                b=ref[ref.date==r.date].iloc[0];o=ora[ora.date==r.date].iloc[0]
                gains.append(dict(market=m,date=r.date,reference=b.hit,recombined=r.hit,attainable=o.unione,
                                  extra=r.hit-b.hit,missed=o.unione-r.hit))
    idx=resampling(82)
    for names in (PRIMARY,FOLLOW,('ALTO','BASSO'),('PRIMI_DUE',)):
        pool=[(key,v) for key,v in panels.items() if key[1] in names]
        sims=np.stack([np.nanmean(v[idx],axis=1) for key,v in pool],axis=1)
        means=np.array([np.nanmean(v) for key,v in pool]);sd=sims.std(axis=0,ddof=1)
        z=np.divide(sims-means,sd,out=np.zeros_like(sims),where=sd>0)
        q=np.quantile(np.max(np.abs(z),axis=1),.95)
        for i,((m,model,metric),v) in enumerate(pool):
            lo,hi=np.quantile(sims[:,i],[.025,.975])
            stats.append(dict(market=m,model=model,metric=metric,delta=means[i],lo=lo,hi=hi,
                       simultaneous_lo=means[i]-q*sd[i],simultaneous_hi=means[i]+q*sd[i],
                       n_comparisons=len(pool),valid_months=np.isfinite(v).sum(),replicates=10000,block=6))
    keys=list(tail_panels)
    sims=np.stack([tail_panels[k][idx].mean(axis=1) for k in keys],axis=1)
    means=np.array([tail_panels[k].mean() for k in keys]);sd=sims.std(axis=0,ddof=1)
    z=np.divide(sims-means,sd,out=np.zeros_like(sims),where=sd>0)
    q=np.quantile(np.max(np.abs(z),axis=1),.95)
    tail=[dict(market=k[0],model=k[1],delta=means[j],sim_lo=means[j]-q*sd[j],sim_hi=means[j]+q*sd[j],
               comparisons=len(keys)) for j,k in enumerate(keys)]
    save('TOP2_DELTA.csv',tail);save('AMPIEZZA_SINTESI.csv',width_table)
    save('SINTESI.csv',summary);save('LIMITI.csv',oracle);save('INTERVALLI.csv',stats)
    save('ACCORDO.csv',conditional);save('TOP_ASSOLUTI.csv',targets);save('MARGINE_MENSILE.csv',gains)


if __name__=='__main__':
    main()
