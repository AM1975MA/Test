"""Parquet round trip on synthetic only. No fallback from a failed real-data gate."""
import os
for name in ['OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS','POLARS_MAX_THREADS']:
    os.environ[name]='1'
from datetime import datetime,timezone
import numpy as np
import pandas as pd
import polars as pl
from src.data import freeze,SCHEMA,C,ROOT
from src.gates import require
from src.noise import simulate
from src.pipeline import panel,section,outcomes

def matrices(bars,cal):
    ids=bars['listing_id'].unique().sort().to_numpy()
    date=cal['date'].to_numpy()
    i=np.searchsorted(date,bars['date'].to_numpy())
    j=np.searchsorted(ids,bars['listing_id'].to_numpy())
    p=dict(ids=ids)
    for k in ['open','high','low','close','volume','cash_dividend','split_ratio',
              'is_member','is_leveraged_or_inverse']:
        a=np.full((len(date),len(ids)),np.nan)
        a[i,j]=bars[k].cast(pl.Float64).to_numpy()
        p[k]=a
    for k,default in [('status','MISSING'),('asset_class','')]:
        a=np.full((len(date),len(ids)),default,dtype='U25')
        a[i,j]=bars[k].fill_null(default).to_numpy()
        p[k]=a
    # Incomplete event ledgers require external reconciliation. Never infer zero actions.
    return p

def export_example(folder):
    require()
    folder.mkdir(exist_ok=True,parents=True)
    T,N=360,64
    p=simulate(1827,T,N)
    ids=np.array([f'SYNTH{i:03}' for i in range(N)])
    cal=pl.DataFrame({'date':pd.bdate_range('2021-01-04',periods=T).date.tolist()})
    cal=cal.with_columns(pl.col('date').cast(pl.Datetime('us','UTC')).dt.offset_by('22h').alias('cutoff'))
    q=pl.DataFrame({k:a.ravel() for k,a in p.items() if k!='ids'})
    q=q.with_columns(pl.Series('date',np.repeat(cal['date'].to_numpy(),N)),
        pl.Series('listing_id',np.tile(ids,T)),pl.Series('ticker',np.tile(ids,T)),
        pl.lit('TR').alias('universe'),pl.lit('EUR').alias('currency'),
        pl.lit('SYNX').alias('mic'),pl.lit(None).alias('isin'),pl.lit(None).alias('adj_close'),
        pl.col('is_member').cast(pl.Boolean),pl.col('is_leveraged_or_inverse').cast(pl.Boolean))
    q=q.join(cal,on='date').rename({'cutoff':'known_at'}).select(list(SCHEMA)).cast(SCHEMA)
    q.write_parquet(folder/'prices.parquet',compression='zstd')
    cal.write_parquet(folder/'sessions.parquet')
    clean=freeze(pl.read_parquet(folder/'prices.parquet'),cal,'TR')
    clean.write_parquet(folder/'prices_clean.parquet')
    a=panel(matrices(clean,cal))
    names=list(a[1])
    keys=clean.select(['date','listing_id']).sort(['date','listing_id'])
    keys.with_columns(pl.Series('r',a[0]['ret'].ravel())).fill_nan(None).write_parquet(folder/'returns.parquet')
    keys.with_columns([pl.Series(k,v.ravel()) for k,v in a[4].items()]).write_parquet(folder/'costs.parquet')
    X=[]; y={5:[],21:[]}; raw=[]; idx=[]
    keep=np.zeros_like(a[3])
    clusters=np.full(keep.shape,-1,dtype=np.int32)
    for t in range(C['first_train'],T):
        s=section(a,t)
        keep[t,s['ix']]=True
        clusters[t,s['pre']]=s['cluster']
        idx.extend(t*N+s['ix'])
        raw.append(s['raw'])
        X.append(s['X'])
        for h in y:
            y[h].append(outcomes(a,t,h,s))
    keys.with_columns(pl.Series('adv21',a[2].ravel()),pl.Series('eligible_before_clones',a[3].ravel()),
                      pl.Series('selected',keep.ravel())).write_parquet(folder/'universe.parquet')
    keys.with_columns(pl.Series('component',clusters.ravel())).write_parquet(folder/'clusters.parquet')
    ix=np.asarray(idx)
    rows=keys[ix.tolist()]
    cols=names+[prefix+k for prefix in ['rank_','z_','class_rank_','class_z_'] for k in names]
    rows.hstack(pl.DataFrame(np.column_stack([np.vstack(raw),np.vstack(X)]),schema=cols,
        orient='row')).write_parquet(folder/'features.parquet')
    for h in y:
        zz=np.vstack(y[h])
        t=ix//N
        dt=np.r_[cal['date'].to_numpy(),np.datetime64('NaT','D')]
        f=rows.with_columns(pl.Series('entry',dt[np.minimum(T,t+1)]),
                  pl.Series('end',dt[np.minimum(T,t+1+h)]),
                  *[pl.Series(k,zz[:,i],nan_to_null=True) for i,k in enumerate(['r_future','y_vol','y_resid'])])
        dest=folder/f'targets_{h}d.parquet'
        f.write_parquet(dest)
        again=pl.read_parquet(dest)
        assert (again['end'].is_null()==again['r_future'].is_null()).all()
        assert rows.equals(again.select(rows.columns))
        valid=t+1+h<T
        j=ix[valid]%N
        np.testing.assert_allclose(again['r_future'].to_numpy()[valid],
             p['open'][t[valid]+h+1,j]/p['open'][t[valid]+1,j]-1)
    assert rows.equals(pl.read_parquet(folder/'features.parquet').select(rows.columns))
    print('Synthetic only',len(q),len(rows),'validated 5/21')

if __name__=='__main__':
    if not __debug__: raise RuntimeError('assertions required')
    export_example(ROOT/'synthetic')
