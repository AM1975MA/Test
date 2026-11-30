"""Quanto migliorano i prefissi della classifica nel contenere i primi due assoluti?"""
from sintesi72 import OUT,MARKETS,resampling,periods,save
import numpy as np
import pandas as pd


def main():
    report=[];panels={}
    for m in MARKETS:
        d=pd.read_csv(OUT/f'AMPIEZZA_{m}.csv.gz').query("objective=='PRIMI2'")
        for lag in (0,1):
            for period,data in periods(d[d.lag==lag]):
                for k in (10,20,50):
                    totals=data.assign(h=(data[['k1','k2']]<=k).sum(axis=1)).pivot(index='date',columns='method',values='h')
                    diff=(totals.PRIMI_DUE-totals.RIF_U69)/2
                    report.append(dict(market=m,lag=lag,period=period,k=k,slots=2*len(diff),
                        reference=totals.RIF_U69.sum(),trained=totals.PRIMI_DUE.sum(),delta=diff.mean()))
                    if lag==0 and period=='TUTTO':
                        panels[m,k]=diff.values
    idx=resampling(82);keys=list(panels);mu=np.array([panels[k].mean() for k in keys])
    sims=np.stack([panels[k][idx].mean(axis=1) for k in keys],axis=1);sd=sims.std(axis=0,ddof=1)
    q=np.quantile(abs((sims-mu)/sd).max(axis=1),.95)
    intervals=[dict(market=k[0],k=k[1],delta=mu[i],lo=mu[i]-q*sd[i],hi=mu[i]+q*sd[i],comparisons=len(keys)) for i,k in enumerate(keys)]
    save('COPERTURA_PRIMI_DUE.csv',report);save('INTERVALLI_COPERTURA.csv',intervals)


if __name__=='__main__':
    main()
