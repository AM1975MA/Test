"""Lettura minima delle matrici W16. Le informazioni della seduta k alimentano solo esecuzione e valorizzazione."""
from comune import *
from motore import cache,market_volume
import gc
def file(k):
    f=inputs/f'Perseo_{k}.zip'
    assert hashlib.file_digest(open(f,'rb'),'sha256').hexdigest()+'  '+f.name in (P/'input.sha256').read_text()
    return zipfile.ZipFile(f)
def initialize(m):
    with arc(31) as a:dates=get(a,(m,'FULL'),'seg',['dates'])['dates']
    days=pd.DatetimeIndex(dates)
    with file('ET181') as z,zipfile.ZipFile(io.BytesIO(z.read('private/ETF/Perseo_ET12_ET14_Ricerca.zip'))) as ar:
        with np.load(io.BytesIO(ar.read(f'et12/dati/D2/{m}.npz'))) as r:
            np.testing.assert_equal(r['dates'],dates)
            symbol=r['bm'].item()
        with np.load(io.BytesIO(ar.read(f'et12/dati/storico/{m}.npz'))) as r:
            q={k:r[k] for k in ['ud1','uneg','recovery','cooldown_rule']}
    with file('F29_Ricerca') as z,np.load(io.BytesIO(z.read(f'Perseo_F29/frozen/corrette/{m}.npz'))) as ar:
        names=ar['names'];bm=list(names).index(symbol)
        ix=pd.DatetimeIndex(ar['dates']).get_indexer(days);assert ix.min()>=20 and np.all(np.diff(ix)==1)
        op,cl,lo=[pd.DataFrame(ar[k][:ix[-1]+1]) for k in ['open','close','low']]
        def pad(x,f):return np.column_stack((x.to_numpy()[-len(days):],np.full((len(days),2),f)))
        x=cl.ffill();pr=x.shift()
        q['gap']=pad((op/pr-1).fillna(0.),0.)
        obs=pad(op.notna(),True);valid=pad(lo.notna(),True)
        q['O']=pad(op.fillna(pr).fillna(1.),1.)
        c=np.where(valid,pad(x.fillna(1.),1.),np.nan)
        rel=c[2:]/c[:-2];good=(c[2:]>c[1:-1])&(rel>rel[:,bm,None])
        if m!='TR':
            vol=ar['volume'];market_volume[m]=vol[ix]
            med=pd.DataFrame(vol).fillna(0.).rolling(20).median().shift().to_numpy()[ix]
            q['grid']=(q['O'],np.where(valid,pad(lo.fillna(pr).fillna(1.),1.),np.nan),pad(pr.fillna(1.),1.),obs,np.where(good,c[2:],np.nan),med,None)
    del op,cl,lo,x,pr,c,rel,obs,valid
    gc.collect()
    if m=='TR':
        with file('EQ17_dati') as z:
            with np.load(io.BytesIO(z.read('conto_TR/assi.npz'))) as a:
                np.testing.assert_equal(a['names'],names);np.testing.assert_equal(a['dates'],dates)
            with np.load(io.BytesIO(z.read('conto_TR/barre.npz'))) as a:
                op,lo,hi,close,vol,div,sp,obs=np.moveaxis(a['raw'],2,0)
                assert np.all((sp==1)|~np.isfinite(sp))
                pc=a['pc'];ok=(op>0)&np.isfinite(op)&(pc>0)
                mark=pd.DataFrame(np.where(ok,op,np.nan)).ffill().fillna(1).to_numpy()
                valid=(obs==1)&(vol>0)&(lo>0)&(hi>=lo)&(close>0)&(op>0)&(op<=hi+1e-6)&(op>=lo-1e-6)
                med=pd.DataFrame(np.where(valid,vol,0.)).rolling(20).median().shift().to_numpy()
                np.testing.assert_allclose(med[20:],a['med'][20:])
                market_volume[m]=vol
                q['grid']=(mark,lo,pc,ok,np.where(good[:,:-2],close[2:],np.nan),med,np.nan_to_num(div))
    cache[m]=q
    print(m,q['O'].shape,flush=True)
if __name__=='__main__':
    for m in ['EU','USA','TR']:initialize(m);cache.clear();market_volume.clear()
