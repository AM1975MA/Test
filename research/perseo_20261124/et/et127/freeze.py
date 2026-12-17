"""Compose only from the locked pairs and pre-plan covariance."""
from pathlib import Path
import pandas as pd,numpy as np,sys
D=Path('et127/out')
sys.path.insert(0,'et126')
from build import data,plans,cov,M,rd
def lock():
    p=plans()
    c=rd('et121b/out/choices.csv')
    rows=[]
    for m in M:
        d=data(m);names=pd.Index(d['names']);day=pd.DatetimeIndex(d['dates'])
        for (dt,r,s),g in c[c.market==m].groupby(['date','rose','selector']):
            pair=g.sort_values('slot').ticker.tolist()
            assert len(set(pair))==2
            k=day.get_loc(dt);idx=names.get_indexer(pair)
            assert k>64 and idx.min()>=0 and p.loc[(m,dt),'known']<dt
            mat=cov(d,idx,k-64,k)
            den=mat.trace()-2*mat[0,1]
            fallback=not np.isfinite(den) or den<=1e-16
            w=.5 if fallback else np.clip((mat[1,1]-mat[0,1])/den,0,1)
            rows.append(dict(market=m,date=dt,rule=r+s,a=pair[0],b=pair[1],mv=w,fallback=fallback,last=str(day[k-1].date())))
    f=pd.DataFrame(rows);assert len(f)==1566 and f.groupby(['market','date']).size().eq(9).all()
    print(f.groupby('market').fallback.sum());f.to_csv(D/'plans.csv',index=False,float_format='%.17g')
if __name__=='__main__':lock()
