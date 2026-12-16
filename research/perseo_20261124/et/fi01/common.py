"""Private D2 panels. The two calendars are intentionally different."""
from pathlib import Path
import numpy as np, pandas as pd
import os,hashlib,zipfile,io,gzip,ast
from types import SimpleNamespace
M=['USA','EU','TR']
D=Path(os.environ['ETF'])
O=Path('out'); O.mkdir(exist_ok=True)
MONTH=pd.period_range('2020-01','2026-10',freq='M')
def check():
    for path,root in [('inputs.sha256',Path('.')),('private.sha256',D)]:
        for line in Path(path).read_text().splitlines():
            digest,f=line.split('  ')
            with (root/f).open('rb') as h:
                assert hashlib.file_digest(h,'sha256').hexdigest()==digest,f
def save(rows,name):
    f=pd.DataFrame(rows)
    data=f.to_csv(index=False,float_format='%.14g').encode()
    if name.endswith('.gz'):data=gzip.compress(data,compresslevel=7,mtime=0)
    (O/name).write_bytes(data)
def read(name):return pd.read_csv(O/name,float_precision='round_trip',keep_default_na=False,na_values=[''])
def qfile(p):
    with zipfile.ZipFile(D/'Perseo_Q_Ricerca_20261213.zip') as z:
        return pd.read_csv(z.open('inputs/Perseo_F29/frozen/project/'+p))
def raw(m):
    with zipfile.ZipFile(D/'Perseo_ET20_Ricerca.zip') as z:
        with np.load(io.BytesIO(z.read('et20/dati/'+m+'.npz'))) as a:
            return pd.DatetimeIndex(a['dates']),a['names'],a['close'],a['open']
def data(m):
    dates,nm,c,o=raw(m)
    assert dates.is_unique and dates.is_monotonic_increasing and dates[-1]==pd.Timestamp('2026-11-02')
    fam=qfile('u69/FAMIGLIE.csv')
    tr=qfile('u64/results/CATALOGO_TR.csv')
    if m=='USA':
        f=fam.query("market=='USA'").set_index('ticker').family.reindex(nm)
        assert set(nm[f.isna()])=={'XSD','KIE'}
        families=np.where(f.isna(),nm,f.to_numpy()).astype(str)
    elif m=='EU':
        base=pd.read_csv('../et46/out/eu_universe.csv').query("in_base").set_index('symbol').loc[nm]
        lit=Path('../et55/u55.py').read_text().split('TICKERS=')[1].splitlines()[0]
        add=[n+'.DE' for n in ast.literal_eval(lit).split()]
        b=tr.set_index('symbol').loc[add]
        assert len(b)==32 and b['isin'].is_unique and not set(b['isin'])&set(base['isin'])
        assert b.status.eq('AMMISSIBILE').all() and b.xetra_status.eq('ADMITTED').all()
        td,tn,tc,to=raw('TR')
        idx=pd.Index(tn).get_indexer(b['isin']);assert idx.min()>=0
        def extend(x,y):
            v=pd.DataFrame(y[:,idx],index=td).reindex(dates).to_numpy(copy=True)
            v[dates.values[:,None]<pd.to_datetime(b.listing_first_date).values[None,:]]=np.nan
            return np.column_stack((x,v))
        c,o=extend(c,tc),extend(o,to)
        nm=np.r_[nm,add]; families=np.r_[base.family,b.family].astype(str)
    else:
        b=tr.set_index('isin').loc[nm]
        assert b.status.eq('AMMISSIBILE').all() and b.listing_first_date.notna().all()
        mask=dates.values[:,None]<pd.to_datetime(b.listing_first_date).values[None,:]
        c[mask]=np.nan;o[mask]=np.nan
        families=b.family.to_numpy().astype(str)
    assert len(set(nm))==len(nm)==dict(USA=76,EU=191,TR=1848)[m]
    assert not set(families)&{'nan','None',''}
    for a in [c,o]: a[~(np.isfinite(a)&(a>0))]=np.nan
    plans=pd.read_csv('../et35/out/signals.csv').query('market==@m').reset_index(drop=True)
    assert np.array_equal(plans.month,MONTH.astype(str)) and (plans.cutoff<plans.date).all()
    assert (plans.base_w<=.5).all()
    assert (plans.end.iloc[:-1].values==plans.date.iloc[1:].values).all()
    assert all(dates[dates.get_loc(r.date)-1]==pd.Timestamp(r.cutoff) for r in plans.itertuples())
    return SimpleNamespace(d=dates,n=nm,c=c,o=o,f=families,p=plans,m=m)
def first(a,t):return a.d.searchsorted(t.start_time)
def unique(j,a):
    order=j[np.argsort(a.n[j])]
    return np.sort(order[np.unique(a.f[order],return_index=True)[1]])
def returns(a,j,s,e):
    return a.o[e,j]/a.o[s,j]-1
def sha(x):return hashlib.sha256(np.ascontiguousarray(x).tobytes()).hexdigest()
