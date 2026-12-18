import sys
sys.path.insert(0,'et153')
from core import *
import hashlib
Z=Path('et154')
def save(df,n):df.to_csv(Z/(n+'.csv'),index=False,float_format='%.15g')
def modify(h,t,row,f):
    i,j=h.days.get_indexer([row.date,row.end]);k=h.names.get_loc(row.ticker)
    assert 0<i<j and np.isclose(t[i,k],row.weight)
    t[i:j,-2]+=f*t[i:j,k];t[i:j,k]*=1-f
    return i,j
def decisions(m):
    return rd('et153/history.csv').query('m==@m and plan').copy()
def isolated(m):
    with e.data(m) as h:
        v=e.c.run_native(h.pk,h.tape,'base')['nav']
        r=[]
        for n,row in enumerate(decisions(m).itertuples()):
            rec=[row.Index,m,row.date,row.ticker,row.end]
            for f in [.5,1.]:
                t=h.tape.copy();i,j=modify(h,t,row,f)
                b=e.c.run_native(h.pk,t,'base')['nav']
                assert abs(b.iloc[:i+1]-v.iloc[:i+1]).max()<1e-7
                rec.append((b.iloc[j]-v.iloc[j])/v.iloc[i])
            r.append(rec)
            if n%25==0:print(m,n,flush=True)
        save(pd.DataFrame(r,columns='idx m date ticker end half veto'.split()),'isolated_'+m)
if __name__=='__main__':
    with ProcessPoolExecutor(3) as pool:list(pool.map(isolated,M))
