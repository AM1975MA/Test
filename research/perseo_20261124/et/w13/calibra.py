import pandas as pd,numpy as np,sys
from pathlib import Path
sys.path.insert(0,str(Path('orig/Perseo_F29/frozen').resolve()))
import regenerate_f7 as r
s=r.syn
p=pd.read_pickle('rebuild/full/pairs.pkl')
assert (p.known<p.date).all()
f=s.calibrate(s.proposals(p,s.END))
base=s.choose(f,s.END)[0]
logs=[]
for k in pd.period_range('2022-05','2026-10',freq='M'):
 b=k.start_time;end=k.end_time.normalize()
 x=p.loc[p.date<=end].copy()
 x.loc[x.end>=b,['y','dd']]=np.nan
 z=s.calibrate(s.proposals(x,end))
 assert (z.last_maturity.isna()|(z.last_maturity<z.date.dt.to_period('M').dt.start_time)).all()
 a=s.choose(z,end)[0]
 for m in ['TR','USA','EU']:
  tag='CAL_MEAN_DD0'
  pd.testing.assert_frame_equal(a[m][tag],base[m][tag].loc[:end],check_dtype=False)
  logs.append([m,str(k),len(a[m][tag]),int((p.end>=b).sum()),'OK'])
pd.DataFrame(logs,columns='area mese piani esiti_non_disponibili verifica'.split()).to_csv('W13/calibrazione.csv',index=False)
