import os
for k in ['OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS','NUMEXPR_NUM_THREADS']:os.environ[k]='1'
import numpy as np,pandas as pd
from pathlib import Path
from assi import *
D=Path('dati'); O=Path('risultati');O.mkdir(exist_ok=True)
K=['market','date','ticker'];G=K[:2];M=['USA','EU','TR'];HS=['5','10','21','M']
def save(x,path):
    x.to_csv(O/path,index=False,compression={'method':'gzip','mtime':0} if path.endswith('.gz') else None)
def rose():
    a=pd.read_csv(D/'rose.csv.gz',float_precision='round_trip',parse_dates=['date','end','next','prior','macro_date']).sort_values(K).reset_index(drop=True)
    a.slot=a.slot.fillna('')
    assert ((a.prior<a.date)&(a.macro_date<a.date)).all() and not a.duplicated(K).any()
    return a
def prezzi(m):
    with np.load(D/(m+'.npz')) as z:
        return pd.DatetimeIndex(z['dates']),pd.Index(z['names']),z['close'],z['open'],z['volume']
def qcode(d):
    # Riproduce la codifica archiviata Q con ordine esatto di colonne e righe.
    f=pd.DataFrame(index=d.index)
    f['x_orig']=np.where(d.position>0,(11-d.position)/10,0.)
    f['x_inc']=d.slot.ne('').astype(float)
    fixed={'macro_market':.1,'macro_credit':.05,'macro_vol':.25}
    inter={'macro_market_base_mom21':('macro_market','base_mom21'),'macro_credit_rel_beta63':('macro_credit','rel_beta63'),'macro_vol_base_vol21':('macro_vol','base_vol21')}
    n=d.groupby(G).ticker.transform('size')
    cols=[c for c in d if c!='macro_date' and c.split('_')[0] in {'base','curva','mov','rischio','volumi','rel','macro'}]
    assert len(cols)==39
    for col in cols:
        if col in fixed:v=(d[col]/fixed[col]).clip(-4,4)
        elif col in inter:
            one,two=inter[col];v=(f['x_'+one]*f['x_'+two]).where(d[col].notna())
        else:
            group=d.groupby(G)[col];v=(group.rank()-(group.transform('count')+1)/2)*2/(n-1)
        f['x_'+col]=v.fillna(0.);f['x_'+col+'_missing']=v.isna().astype(float)
    return f.to_numpy()
def labels(g,days,names,op,vol,h):
    i=days.get_indexer(g.date);j=names.get_indexer(g.ticker)
    assert i.min()>0 and j.min()>=0
    k=days.get_indexer(g.next) if h=='M' else i+int(h)
    ok=(k>i)&(k<len(days));k=np.where(ok,k,i)
    b=op[k,j];a=op[i,j]
    for x in [a,b,vol[k,j],vol[i,j]]:ok&=np.isfinite(x)&(x>0)
    r=g[K+['position','slot','archive_fallback']].copy()
    r['end']=days[k].where(k>i,pd.NaT);r['ret']=np.where(ok,b/a-1,np.nan)
    r['valid']=r.groupby(G).ret.transform('count')==r.groupby(G).ticker.transform('size')
    if h=='5':
        assert np.array_equal(ok,g.observed)&np.array_equal(r.valid,g.valid)
        np.testing.assert_allclose(r.ret[ok],g.y[ok],atol=1.e-14,rtol=0.)
    return r
def prepare():
    d=rose();X={'Q':qcode(d)};labs=[];status=[]
    for m,g in d.groupby('market'):
        days,names,cl,op,vol=prezzi(m); i=days.get_indexer(g.date)-1;j=names.get_indexer(g.ticker)
        assert i.min()>130 and j.min()>=0
        assert np.array_equal(days[i],g.prior)
        A=assi(cl);res=features(A,i,j)
        for k,a in res.items():
            if k not in X:X[k]=np.zeros((len(d),a.shape[1]))
            X[k][g.index]=a
        z=g[K+['position','slot']].copy()
        for k,axis in enumerate(A['N']):z['VRAJ'[k]]=axis[i,j]
        z['oct']=stato(*[x[i,j] for x in A['N'][:3]])
        status.append(z)
        for h in HS:labs.append(labels(g,days,names,op,vol,h).assign(h=h))
        del A
    save(pd.concat(status),'stati_mensili.csv.gz')
    table=pd.concat(labs).sort_values(['h']+K)
    save(table,'esiti.csv.gz')
    for h,z in table.groupby('h'):
        assert np.array_equal(z.index,np.arange(len(d)))
    assert all(np.isfinite(x).all() for x in X.values())
    np.savez_compressed(O/'segnali.npz',**X)
    print(table.query('date>="2022-01-01"').drop_duplicates(G+['h']).groupby(['h','market']).valid.sum(), flush=True)
if __name__=='__main__':prepare()
