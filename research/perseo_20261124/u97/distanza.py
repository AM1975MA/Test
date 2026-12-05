"""Diagnostic after the primary test: check proximity to the very barrier being predicted."""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score,average_precision_score

def compare(market,cache,full):
    g=pd.read_csv(full/market/'previsioni.csv.gz',parse_dates=['date'])
    with np.load(cache/(market+'.npz')) as bars:
        dates=pd.DatetimeIndex(bars['dates']);names=pd.Index(bars['names']);close=bars['close']
    grouped=[]
    for day,frame in g.groupby('date'):
        t=dates.get_loc(day);ids=names.get_indexer(frame.ticker)
        assert np.all(ids>=0)
        history=np.log(close[t-63:t,ids])
        scale=np.maximum(.002,np.nanstd(np.diff(np.log(close[t-64:t,ids]),axis=0),axis=0))*np.sqrt(10)
        value=(history[-1]-np.max(history[-21:],axis=0))/scale
        grouped.append(frame.assign(vicinanza=value))
    sample=pd.concat(grouped)
    output=[]
    for start in ('2020-01-02','2024-01-02'):
        s=sample[sample.date>=start]
        for name in ['storico_ripartenza','personale_ripartenza','vicinanza']:
            y=s.evento.eq(0);quarters=[]
            for _,f in s.groupby('date'):
                if len(f)<10:continue
                q=len(f)//5
                # Average tied values by their fractional membership at the cutoff.
                f=f.assign(event=f.evento.eq(0).astype(float)).groupby(name).agg(
                    count=('evento','size'),profit=('ret10','mean'),rate=('event','mean')).sort_index()
                n=f['count'];low=(q-(n.cumsum()-n)).clip(lower=0).clip(upper=n)
                high=(q-(n[::-1].cumsum()[::-1]-n)).clip(lower=0).clip(upper=n)
                quarters.append([((high-low)*f.profit).sum()/q,((high-low)*f.rate).sum()/q])
            spread=np.mean(quarters,axis=0)
            output.append([market,start,name,len(s),len(quarters),roc_auc_score(y,s[name]),
                           average_precision_score(y,s[name]),*spread])
    return output

if __name__=='__main__':
    a=argparse.ArgumentParser()
    for arg in ('cache','full','out'):a.add_argument(arg,type=Path)
    p=a.parse_args();rows=[]
    for m in ['EU','USA','TR']:rows.extend(compare(m,p.cache,p.full))
    pd.DataFrame(rows,columns='mercato dal modello casi date_con_quintili auc average_precision spread_rendimento10 spread_frequenza'.split()).to_csv(p.out/'distanza.csv',index=False)
