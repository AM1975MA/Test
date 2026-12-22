import pandas as pd,numpy as np,zipfile,io,os,glob
from pathlib import Path
D=Path('et161')
def load(k):return pd.concat([pd.read_csv(x) for x in sorted(glob.glob('et119/out/'+k+'_*.csv.gz'))],ignore_index=True)
f=load('forecast')
key=['market','date','ticker']
import sys
f=f.loc[f.ok if 'all' in sys.argv else f.ok&f.rep,key].copy()
assert len(f) in [58030,84278] and not f.duplicated(key).any()
def prices(m):
 with zipfile.ZipFile(os.environ.get('PERSEO_Q','private/ETF/Perseo_Q_Ricerca_20261213.zip')) as z:
    d=np.load(io.BytesIO(z.read('inputs/Perseo_F29/frozen/corrette/'+m+'.npz')))
    days=pd.DatetimeIndex(d['dates']);names=pd.Index(d['names'])
    o,c,v=[d[k].astype(float) for k in ['open','close','volume']]
    if m!='USA':
        t,u=[pd.read_csv(z.open('prova/data/'+n+'.csv'),float_precision='round_trip') for n in ('d_variazioni','d_ottobre_locale')]
        a=pd.concat([t,u[u.market.eq('TR')]]).query('market==@m')
        i=days.get_indexer(pd.to_datetime(a.day));j=names.get_indexer(a.ticker)
        assert min(i)>=0 and min(j)>=0
        c[i,j]=a.close.values;ok=a.uso.values=='scambi'
        v[i[ok],j[ok]]=a.volume.values[ok];o[i[ok],j[ok]]=a.open.values[ok]
    return days,names,o,c,v



