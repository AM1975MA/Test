"""Esporta gli eventi simulati. Esclude prezzi, volumi, quantità e dati grezzi. Cifre complete nel pacchetto privato."""
from infer import read,join,save
import pandas as pd
def run():
    rows=[]
    for pre in ('','f_'):
        f=join(pre+'eseguiti','.csv.gz')
        u=read(pre+'identity')
        k=u[u.arm==u.source][['m','arm']].rename(columns={'m':'market'})
        a=f.merge(k,on=['market','arm'],validate='m:1')
        a=a[a.date>='2024-01-01'].copy()
        a['group']='D' if not pre else 'F';a['side']=a.notional.gt(0).map({True:'BUY',False:'SELL'})
        rows.append(a[['group','market','arm','scenario','date','ticker','kind','side']])
    save(pd.concat(rows,ignore_index=True),'events.csv.gz')
if __name__=='__main__':run()
