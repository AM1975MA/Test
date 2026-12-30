"""Store the threshold-independent raw features once. No precision reduction."""
from pathlib import Path
import polars as pl
import pandas as pd,numpy as np
from noise_g import LEVELS,green
P=Path('private')
def compact(m,feeds):
    cols=pl.read_parquet_schema(P/'1000000'/(m+'_features.parquet')).names()
    common=cols[:16]+['asset','sid','date','adv21','spread_bps','negative_estimate']
    assert common[0]=='rev1' and common[15]=='vrel21'
    paths=[P/str(l)/(m+'_features.parquet') for l in LEVELS]
    x=pl.scan_parquet(paths).select(common).with_columns(pl.col('asset').cast(pl.String))
    y=x.unique(subset=['sid','asset']).sort(['sid','asset']).collect(engine='streaming')
    # The feature values depend only on the instrument's past, not on the view.
    for p in paths:
        t=pl.read_parquet(p,columns=common).select(common).with_columns(pl.col('asset').cast(pl.String))
        select=t.select('sid','asset')
        check=select.join(y,on=['sid','asset'],how='left',maintain_order='left',validate='m:1').select(common)
        assert t.equals(check),p
    y.write_parquet(P/(m+'_features.parquet'),compression='zstd',compression_level=5)
    feeds.append([m,y.height,len(paths)])
def overlap():
    rows=[]
    for l in LEVELS:
        sets={}
        for m in ['TR','EU']:
            a=pd.read_parquet(P/str(l)/(m+'_members.parquet'))
            sets[m]={k:set(q.asset) for k,q in a[a.keep].groupby(['sid','view'],observed=True)}
        x=pd.read_csv(P/str(l)/'TR_dates.csv').query("phase=='post'")
        for h,g in x.groupby('H'):
            for v in ['RESEARCH','STRESS']:
                d=[]
                for t in g.sid:
                    a,b=[sets[m].get((t,v),set()) for m in ['TR','EU']]
                    if a or b:d.append(len(a&b)/len(a|b))
                rows.append([l,v,h,len(d),np.median(d),np.mean(d)])
    pd.DataFrame(rows,columns=['adv','view','H','days','median_Jaccard','mean_Jaccard']).to_csv('results/overlap.csv',index=False)
if __name__=='__main__':
    green()
    feeds=[]
    overlap()
    for m in ['TR','EU','USA']:
        compact(m,feeds)
        print(feeds[-1],flush=True)
    pd.DataFrame(feeds,columns=['market','unique_features','levels']).to_csv('results/features.csv',index=False)
