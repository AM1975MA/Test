"""Eseguire da tmp. Prima dati di vigilia, poi esiti. Rendimenti in punti percentuali."""
from pathlib import Path
import numpy as np,pandas as pd,sys,hashlib,json
from scipy.stats import rankdata
sys.path.insert(0,"tc09")
import conto as tc
O=Path('../op2/out');P=Path('../p2')
def save(rows,key,path=O):
    pd.DataFrame(rows).to_csv(path/(key+'.csv'),index=False,float_format='%.11g')
def compound(x):
    return 100*np.expm1(np.log1p(np.asarray(x)*.01).sum())
def dd(x):return 100*(x/np.maximum.accumulate(x)-1).min()
def code(x):return hashlib.sha256(x.tobytes()).hexdigest()
def inputs(m,d,names):
    if m=='TR':
        with np.load('data/fonte/conto_TR/assi.npz') as z:
            np.testing.assert_array_equal(z['names'],names);np.testing.assert_array_equal(z['dates'],d)
        with np.load('data/fonte/conto_TR/barre.npz') as b:
            o,l,hi,c,v,div,sp,obs=np.moveaxis(b['raw'],2,0)
            assert np.all((sp==1)|~np.isfinite(sp))
    else:
        with np.load(f'data/fonte/Perseo_F29/frozen/corrette/{m}.npz') as b:
            np.testing.assert_array_equal(b['names'],names)
            k=pd.DatetimeIndex(b['dates']).get_indexer(d)
            assert np.all(np.diff(k)==1) and k.min()>0
            o,l,hi,c,v=[b[key][k].astype(float) for key in ('open','low','high','close','volume')]
            obs=np.isfinite(o);div=np.zeros_like(c)
    valid=(obs==1)&(o>0)&(c>0)&(hi>=l)&(l>0)&(v>0)&(o<=hi*1.00001)&(o>=l*.99999)&(c<=hi*1.00001)&(c>=l*.99999)
    c=np.where(valid,c,np.nan);div=np.nan_to_num(div)
    turn=np.where(valid,v*c,0)
    u=pd.read_csv('data/fonte/W17/privato/universo.csv').query("market==@m").set_index('ticker').loc[names]
    assert u.ammesso.all() and u.gruppo17.notna().all() and u.index.is_unique
    return c,div,turn,u

G=['FULL']+[f'{n:02d}{s}' for n in range(1,16) for s in 'AB']
AREAS=['TR','USA','EU']
def key(m,g):return m+'_'+g
def loadmk(m):
    with np.load(f'data/sim8/{m}_mercato.npz') as z:e=dict(z)
    with np.load(f'data/fonte/Perseo_F29/frozen/corrette/{m}.npz') as z:names=z['names'].astype(str)
    d=pd.DatetimeIndex(e['days']);fx=tc.rates(m,d)
    assert (e['mo']==np.flatnonzero(~d.to_period('M').duplicated())).all()
    return e,d,names,fx
def rank(x):
    return (rankdata(x,axis=0)-.5)/len(x)-.5
