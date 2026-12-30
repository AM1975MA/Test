from pathlib import Path
import numpy as np,pandas as pd,pyarrow.parquet as pq,sys
from panel_g import calendar
P=Path('private')
def inspect(m):
    us=m=='USA'
    d=calendar(us)
    tag='USA' if us else 'XETRA'
    k='ticker' if us else 'isin'
    price=pd.read_parquet('../d01/private/'+tag+'_research_D.parquet',columns=[k,'date','close','open','volume','source_code'])
    if us:
        q=pd.read_csv('../f01/private/basis_snapshots.csv',parse_dates=['date']).drop_duplicates(['date','ticker'])
        lookup=price.set_index(['date','ticker'])
        lookup.update(q[q.date>='2026-10-12'].set_index(['date','ticker'])[['open','close']])
        price=lookup.reset_index()
    ids=pd.Index(sorted(price[k].unique()))
    i=d.get_indexer(price.date)
    j=ids.get_indexer(price[k])
    def mat(col):
        z=np.full((len(d),len(ids)),np.nan)
        z[i,j]=price[col]
        return z
    o,c,v=map(mat,['open','close','volume'])
    with np.errstate(divide='ignore',invalid='ignore'):
        gap=o/np.roll(c,1,axis=0)-1
    alerts=[]
    for f in sorted(P.glob('*/'+m+'_outcomes.parquet')):
        a=pd.read_parquet(f)
        a=a[a.fwd.notna()].drop_duplicates(['sid','H','asset'])
        for h,b in a.groupby('H'):
            ix=b.sid.to_numpy()+1
            jx=ids.get_indexer(b.asset)
            assert jx.min()>=0
            e=d.get_indexer(b.exit)
            for i0 in range(h+1):
                t=ix+i0
                g=gap[t,jx]
                flag=(np.abs(g)>.18)&(t<=e)
                if flag.any():
                    z=b.loc[flag,['asset','sid','H','entry','exit','fwd']].copy()
                    t0=t[flag];k0=jx[flag]
                    z['date']=d[t0];z['gap']=g[flag];z['adv']=int(f.parent.name)
                    z['prior_close']=c[t0-1,k0];z['open']=o[t0,k0];z['close']=c[t0,k0];z['vol']=v[t0,k0]
                    alerts.append(z)
    if alerts:
        a=pd.concat(alerts,ignore_index=True).sort_values('gap',key=lambda a:a.abs(),ascending=False)
        a.to_csv(P/(m+'_gaps.csv'),index=False)
        print(a.groupby('adv').size(),flush=True)
        print(a.drop_duplicates(['asset','date'])[['asset','date','gap','open','close','vol','fwd','adv']].head(38).round(4).to_string(index=False),flush=True)
if __name__=='__main__':inspect(sys.argv[1])
