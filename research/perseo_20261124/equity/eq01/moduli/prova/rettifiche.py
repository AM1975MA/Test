"""Q1. Correzioni documentate di D2 su copie locali, senza estensione del calendario."""
from pathlib import Path
import hashlib
import pandas as pd
import numpy as np

HERE=Path(__file__).resolve().parent
NPZ=HERE.parent/'inputs/Perseo_F29/frozen/corrette'
DATA=HERE/'data'
OUT=HERE/'out'
KEY=['market','ticker','day']
COL=['open','high','low','close','volume']
HASH={'variazioni':'3e22c8edf383888212d66d47b46e62891b8a9ea5c6669e681cc2fc91d2959765',
      'ottobre_locale':'22137ae5436dd37c0a7214d32b898b2b9b1761cba58bb5c754ef202d2bd050c5'}
N={'USA':0,'EU':21,'TR':91}
def fonte():
    tables=[]
    for s,h in HASH.items():
        path=DATA/f'd_{s}.csv'
        if hashlib.sha256(path.read_bytes()).hexdigest()!=h:
            raise ValueError('Impronta D2 diversa')
        a=pd.read_csv(path,float_precision='round_trip')
        if s=='ottobre_locale':
            a=a[a.market.eq('TR')]
        tables.append(a)
    d=pd.concat(tables,ignore_index=True)
    d=d[d.uso.eq('scambi')].copy()
    check(d)
    return d

def check(d):
    if d.duplicated(KEY).any() or d[KEY].isna().any().any():
        raise ValueError('Chiavi non univoche')
    if not ((d[COL]>0)&np.isfinite(d[COL])).all().all():
        raise ValueError('Prezzo o volume mancante')
    if not (d.open.between(d.low,d.high)&d.close.between(d.low,d.high)).all():
        raise ValueError('Incoerenza della barra')
    if not ((d.prima<d.day)&(d.day<d.dopo)&(d.fattore>0)&((d.fattore_dopo/d.fattore-1).abs()<=1.e-6)).all():
        raise ValueError('Scala D2 non valida')

def carica(m,base=False):
    if m not in N:
        raise ValueError('Conto non valido')
    with np.load(NPZ/(m+'.npz'),allow_pickle=False) as raw:
        a={k:raw[k] for k in raw.files}
    if base or m=='USA':return a
    d=fonte()
    v=d[d.market==m]
    if len(v)!=N[m]:raise ValueError('Conteggio D2 inatteso')
    i=pd.DatetimeIndex(a['dates']).get_indexer(pd.to_datetime(v.day))
    j=pd.Index(a['names']).get_indexer(v.ticker)
    if min(i.min(),j.min())<0 or not np.isnan(a['close'][i,j]).all():
        raise ValueError('Fuori griglia o chiusura esistente')
    for col in COL:a[col][i,j]=v[col].to_numpy()
    return a

def copertura(a,g,horizon,variant):
    d=g[['market','date','end','ticker']].copy()
    days=pd.DatetimeIndex(a['dates'])
    before=days.get_indexer(pd.to_datetime(d.date))
    if (before<0).any():raise ValueError('Origine fuori calendario')
    j=pd.Index(a['names']).get_indexer(d.ticker)
    if (j<0).any():raise ValueError('Linea fuori archivio')
    if horizon=='h5':
        endpos=before+5
        ok=endpos<days.searchsorted(pd.Timestamp('2026-11-02'),side='right')
        d['end']=days[np.where(ok,endpos,before)].where(ok,pd.NaT).strftime('%Y-%m-%d')
    elif horizon!='T00':raise ValueError('Orizzonte sconosciuto')
    z=d.end.notna().to_numpy()
    d=d.loc[z].copy()
    after=days.get_indexer(pd.to_datetime(d.end))
    if (after<0).any():raise ValueError('Fine fuori calendario')
    def leg(ix):
        op,hi,lo,cl,v=[a[c][ix,j[z]] for c in COL]
        good=np.isfinite(op)&(op>0)
        liquid=good&np.isfinite(v)&(v>0)
        geometry=(np.isfinite(lo)&np.isfinite(hi)&np.isfinite(op)&np.isfinite(cl)&
                  (lo>0)&(lo<=np.minimum(op,cl))&(hi>=np.maximum(op,cl)))
        return np.vstack([good,liquid,geometry])
    flags=leg(before[z])&leg(after)
    fields=['aperture','volumi','geometria']
    d[fields]=flags.T
    keys=['market','date','end']
    counts=d.groupby(keys,sort=True)[fields].all()
    counts['congiunti']=counts.volumi&counts.geometria
    counts['mancanti']=d[~d.volumi].groupby(keys).ticker.agg(lambda x:','.join(sorted(x))).reindex(counts.index,fill_value='')
    return counts.reset_index().assign(variant=variant,orizzonte=horizon)
def verify(w):
    key=['market','date','end','variant']
    t=pd.read_csv(DATA/'d_finestre.csv')
    v=t[t.variant.isin(['T','D2'])].copy()
    q=w[w.orizzonte=='T00']
    fields=['aperture','volumi','geometria']
    for name in fields:
        x=v.set_index(key)[name].sort_index()
        y=q.set_index(key)[name].sort_index()
        pd.testing.assert_series_equal(x,y,check_names=False)
    p=pd.read_csv(DATA/'d_n4.csv').dropna(subset=['end']).set_index(key[:3]).valid.sort_index()
    u=w[(w.orizzonte=='h5')&(w.variant=='T')].set_index(key[:3]).volumi.sort_index()
    pd.testing.assert_series_equal(p,u,check_names=False)
def main():
    source=pd.read_csv(HERE.parent/'sviluppo/risultati/t00_esiti.csv',usecols=['market','ticker','date','end'])
    source=source[source.date>='2022-01-01']
    assert not source.duplicated(['market','ticker','date']).any()
    d=fonte()
    e=pd.read_csv(DATA/'d_n1.csv').rename(columns={'date':'day'})
    assert len(e)==13 and d.merge(e,on=KEY).empty
    t=pd.read_csv(DATA/'d_exh8.csv')
    assert not t.day.isin(d.day).any() and t.volume.isna().all()
    x=pd.read_csv(DATA/'d_stacchi.csv')
    xy=x.merge(e[['ticker','day','open_base','open_same_scale']],left_on=['ticker','date'],right_on=['ticker','day'],validate='m:1')
    assert len(x)==len(xy)==8
    for v,z in [('open_T','open_base'),('open_adj','open_same_scale')]:
        assert np.allclose(xy[v],xy[z],atol=1.e-9,rtol=0.)
    out=[]
    for m in N:
        g=source[source.market.eq(m)]
        for case in ('T','D2'):
            a=carica(m,case=='T')
            for h in ('h5','T00'):
                out.append(copertura(a,g,h,case))
            del a
    z=pd.concat(out,ignore_index=True)
    verify(z)
    z.to_csv(OUT/'d_finestre.csv',index=False)
    s=z.groupby(['orizzonte','variant','market']).agg(n=('date','size'),aperture=('aperture','sum'),volumi=('volumi','sum'),geometria=('geometria','sum'),congiunti=('congiunti','sum'))
    s.to_csv(OUT/'d_copertura.csv')
    print(s.to_string())
    z['month']=z.date.str[:7]
    assert not z.duplicated(['market','month','orizzonte','variant']).any()
    print('Mesi completi comuni')
    print(z.groupby(['orizzonte','variant','month']).volumi.sum().eq(3).groupby(level=[0,1]).sum())
    d[KEY+['symbol','uso','fattore']+COL].to_csv(OUT/'d_applicate.csv',index=False)
if __name__=='__main__':main()
