"""F2. Solo dati antecedenti all'apertura. La selezione non vede nessuna etichetta."""
from freeze import rd,D,K,save
import pandas as pd,numpy as np
x=rd(D/'features.csv.gz')
x=x[(x.date>='2024-01')&x.avail&x.rep&(x.dir>0)].copy()
x['pace_z']=x.speed*np.sqrt(20)/np.exp(x.lv)
a=[]
for (m,dt),g in x.groupby(['market','date']):
    u=g[g.event];v=g[~g.event].sort_values(['position','ticker'])
    if u.empty:continue
    for p in u.itertuples():
        row=dict(m=m,date=dt,month=dt[:7],high=p.ticker,n=len(u),controls=len(v),low='',dz=np.nan,dv=np.nan,
                 z1=p.pace_z,z0=np.nan,ratio=p.ratio,ratio_control=np.nan)
        if len(v):
            dz=np.abs(p.pace_z-v.pace_z.to_numpy())/.25
            dv=np.abs(p.lv-v.lv.to_numpy())/np.log(1.25)
            feasible=(dz<=1)&(dv<=1)&(p.family_id!=v.family_id.to_numpy())
            if feasible.any():
                j=np.argmin(np.where(feasible,dz**2+dv**2,np.inf))
                q=v.iloc[j]
                assert p.used==q.used and p.family_id!=q.family_id and p.ratio>1>=q.ratio
                row.update(low=q.ticker,dz=dz[j]*.25,dv=dv[j]*np.log(1.25),z0=q.pace_z,ratio_control=q.ratio)
        a.append(row)
b=pd.DataFrame(a)
save(b,'matches.csv.gz')
print(b.groupby('m').agg(events=('date','size'),matched=('low',lambda t:t.ne('').sum())))
