"""Confronti appaiati per mese. Intervalli sincronizzati nei tre panieri."""
from pathlib import Path
import numpy as np
import pandas as pd
OUT = Path(__file__).resolve().parent/'results'
MARKETS = ('USA','EU','TR')
PRIMARY = ('ANALOGHI_FIN','GRUPPI_FIN')
def boot_indices(n):
    rng = np.random.default_rng(692026)
    starts = rng.integers(0,n,(10000,(n+5)//6))
    return ((starts[:,:,None] + np.arange(6))%n).reshape(len(starts),-1)[:,:n]
def calculate(book, out):
    book = book.copy()
    book['month'] = book.date.str[:7]
    summary, effects, by_year = [], [], []
    for period, mask in [('34_MESI',book.month>='2024-01'),('PRIMI_30',book.month<'2026-07'),
                         ('LUG_OTT',book.month>='2026-07')]:
        sample=book[mask]
        for (m,lag,model),g in sample.groupby(['market','lag','model']):
            b=sample[(sample.market==m)&(sample.lag==lag)&(sample.model=='BASE')].set_index('month')
            g=g.set_index('month')
            assert g.index.equals(b.index)
            obs=g.hit.notna()
            paired=obs&b.hit.notna()
            correct=g.hit[obs].sum()
            summary.append(dict(period=period,market=m,lag=lag,model=model,months=len(g),active=g.active.sum(),
                measured=obs.sum(),win=int(correct),slots=2*obs.sum(),accuracy=correct/(2*obs.sum()),
                any_win=(g.hit[obs]>0).mean(),two_win=(g.hit[obs]==2).mean(),ic=g.ic.mean(),
                top10=g.hit10.mean(),p2=g.pct2.mean(),return2=g.pair_return.mean(),
                differ=((g.A!=b.A)|(g.B!=b.B)).sum(),min_scored=int(g.scored.min()),max_scored=int(g.scored.max()),
                paired=paired.sum(),acc_paired=g.hit[paired].mean()/2,base_paired=b.hit[paired].mean()/2,
                pct_scored=(g.scored/g.assets).mean(),pct_observed=(g.observed_population/g.assets).mean()))
            if model=="BASE":continue
            for metric,column,scale in [('accuracy','hit',.5),('ic','ic',1.),('top10','hit10',1.),
                                        ('return2','pair_return',1.),('p2','pct2',1.)]:
                d=(g[column]-b[column]).to_numpy(dtype=float)*scale
                finite=np.isfinite(d)
                rec=dict(period=period,market=m,lag=lag,model=model,metric=metric,months=finite.sum(),delta=np.nanmean(d))
                if period=='34_MESI':
                    choices=boot_indices(len(d))
                    replicas=np.nanmean(d[choices],axis=1)
                    rec['lo'],rec['hi']=np.quantile(replicas,[.025,.975])
                effects.append(rec)
        if period=='34_MESI':
            for (m,lag,model,year),g in sample.groupby(['market','lag','model',sample.month.str[:4]]):
                by_year.append(dict(market=m,lag=lag,model=model,year=year,hit=g.hit.sum(),slots=2*g.hit.count(),ic=g.ic.mean()))
    result=pd.DataFrame(effects)
    # Studentized maximum across all 12 predeclared comparisons. Identical month indices across markets.
    q=book[book.lag==0]
    months=sorted(q.month.unique())
    draws=boot_indices(len(months))
    deviations=[]; layout=[]
    for m in MARKETS:
        market=q[q.market==m]
        for model in PRIMARY:
            for metric,col,scale in [('accuracy','hit',.5),('ic','ic',1.)]:
                pivot=market.pivot(index='month',columns='model',values=col).reindex(months)
                delta=scale*(pivot[model]-pivot['BASE']).to_numpy(dtype=float)
                trials=np.nanmean(delta[draws],axis=1)
                point=np.nanmean(delta); se=trials.std(ddof=1)
                deviations.append(np.abs(trials-point)/se if se>1e-14 else np.zeros(len(draws)))
                layout.append((m,model,metric,point,se))
    critical=np.quantile(np.max(deviations,axis=0),.95)
    for m,model,metric,point,se in layout:
        which=result.market.eq(m)&result.model.eq(model)&result.metric.eq(metric)&result.period.eq('34_MESI')&result.lag.eq(0)
        result.loc[which,['sim_lo','sim_hi']]=[point-critical*se,point+critical*se]
    for name,val in [('SINTESI',pd.DataFrame(summary)),('DELTA',result),('ANNI',pd.DataFrame(by_year))]:
        val.to_csv(out/(name+'.csv'),index=False,float_format='%.10g')
if __name__=='__main__':
    data=pd.read_csv(OUT/'MESI.csv')
    if (OUT/'ADATTIVO_MESI.csv').exists():
        data=pd.concat([data,pd.read_csv(OUT/'ADATTIVO_MESI.csv')],ignore_index=True)
    calculate(data,OUT)
