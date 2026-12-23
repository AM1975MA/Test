"""Ricostruzione degli input privati dai pacchetti sorgente. Nessuna stima."""
import numpy as np,pandas as pd,io,zipfile,subprocess
from pathlib import Path
subprocess.run("sha256sum --quiet -c p1/fonti.sha256".split(),check=True)
Path("privP").mkdir(exist_ok=True)
def prices(m):
 with zipfile.ZipFile('data/ETF/Perseo_Q_Ricerca_20261213.zip') as z:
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
    c[c<=0]=np.nan;o[o<=0]=np.nan
    return days,names,o,c,v

for m in ['TR','USA','EU']:
    days,names,o,c,v=prices(m)
    r=np.load('priv2/'+m+'.npz');np.testing.assert_array_equal(names,r['names'])
    ts=[];seq=[]
    with zipfile.ZipFile("data/ETF/Perseo_ET165.zip") as z:
        for j in range(3,58):
            a=np.load(io.BytesIO(z.read(f'et165/{m}{j}.npz')))
            ts.append(int(a['first']));seq.append(a['tick'])
    assert (np.diff(ts)>0).all() and min(ts)>=181
    ptr=np.cumsum([0]+[len(a) for a in seq])
    np.testing.assert_array_equal(days[ts[21:]].strftime('%Y-%m-%d'),r['dates'])
    print(m,days[ts[0]],days[ts[-1]],len(names),ptr[-1],o.shape)
    np.savez_compressed('privP/'+m+'_data.npz',o=o,c=c,v=v,cut=ts,ids=np.concatenate(seq),ptr=ptr)
