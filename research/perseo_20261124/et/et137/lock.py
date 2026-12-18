import numpy as np,pandas as pd
from scipy.optimize import linear_sum_assignment
from pathlib import Path
def read(k):
    return pd.concat([pd.read_csv(x,float_precision='round_trip') for x in sorted(Path('et119/out').glob(k+'_*.csv.gz'))],ignore_index=True)
if __name__=='__main__':
    f=read('forecast')
    a=f[f.ok&f.rep].reset_index(names='row')
    for path in ['lock','b']:
        z=pd.read_csv('et132/'+path+'/orders.csv.gz')
        assert z.row.equals(a.row)
        a=a.merge(z,on='row',validate='1:1')
    assert len(a)==58030 and not a.duplicated(['market','date','family_id']).any()
    a['risk']=a.p+a.down
    pairs=[]
    for (m,d),g in a.groupby(['market','date']):
        x=g[g.R<=10].sort_values('R')
        y=g[g.R>10].sort_values('row')
        assert len(x)==10 and len(y)>=10
        dist=np.abs(x.risk.values[:,None]-y.risk.values)
        i,j=linear_sum_assignment(dist+1e-10*dist**2)
        assert np.isclose(dist[i,j].sum(),dist[linear_sum_assignment(dist)].sum(),atol=1e-9,rtol=0)
        pairs.extend(zip([m]*10,[d]*10,x.row,y.row.values[j],x.R,x.ORIG.rank().astype(int),x.risk,y.risk.values[j]))
    assert len(pairs)==1740
    pd.DataFrame(pairs,columns='market date sel ctrl R I rs rc'.split()).to_csv('et137/pairs.csv',index=False)
