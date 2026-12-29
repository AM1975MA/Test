"""Offline attribution at the cutoff. Rebuild, never forward/backward fill."""
import pandas as pd
import numpy as np
from pathlib import Path
P=Path('private')
R=Path('results')
MIN=1_000_000
CUT=pd.Timestamp('2024-06-28')

def compare(z):
    z=z[z.date<=CUT].copy()
    if z.duplicated(['date','ticker']).any():raise ValueError('duplicate')
    days=z.date.drop_duplicates().sort_values().tail(21)
    if len(days)!=21 or days.iloc[-1]!=CUT:raise ValueError('dates')
    z=z[z.date.isin(days)]
    g=z.groupby('ticker')
    if not g.size().eq(21).all():raise ValueError('missing sessions')
    a=pd.DataFrame(index=g.size().index)
    for p,v,tag in [('then','then','archive'),('now','now','revised'),('then','now','volume_only'),('now','then','price_only')]:
        price=z['close_'+p]
        qty=z['volume_'+v]
        if not (np.isfinite(price)&np.isfinite(qty)&(price>0)&(qty>0)).all():raise ValueError('invalid')
        a[tag]=(price*qty).groupby(z.ticker).sum()/21
        a['ok_'+tag]=a[tag]>=MIN
    a['switch']=a.ok_archive!=a.ok_revised
    a['by_volume']=a.ok_archive!=a.ok_volume_only
    a['by_price']=a.ok_archive!=a.ok_price_only
    a['days_volume_changed']=(z.volume_then!=z.volume_now).groupby(z.ticker).sum()
    return a

if __name__=='__main__':
    a=compare(pd.read_parquet(P/'June_21.parquet'))
    a.to_csv(P/'attribution.csv')
    print(a.loc[a.switch].round(1).to_string())
