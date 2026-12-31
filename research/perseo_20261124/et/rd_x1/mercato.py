"""Ricostruzione delle barre complete e riscontro sul sottoinsieme preesistente."""
import numpy as np,pandas as pd,sys
from pathlib import Path
assert __debug__
P,F,U=map(Path,sys.argv[1:4])
U.mkdir(parents=True,exist_ok=True)
def run(m):
    with np.load(F/f'run/{m}_piani.npz') as z:d={k:z[k] for k in ('days','mo','bm','ix','op','lo','pc','ok','vol','div','gap','conf','med','ud1','uneg','recovery','cooldown_rule')}
    with np.load(P/f'Perseo_F29/frozen/corrette/{m}.npz') as z:x=dict(z)
    days=d['days'];ix=d['ix'];bm=int(ix[d['bm']])
    k=pd.DatetimeIndex(x['dates']).get_indexer(days)
    assert np.all(np.diff(k)==1) and k.min()>127
    n=len(x['names'])
    past=pd.DataFrame(x['close']).ffill().to_numpy()[k-1]
    gap=np.nan_to_num(x['open'][k]/past-1)
    cl=np.where(np.isfinite(x['low'][k]),x['close'][k],np.nan)
    good=(cl[2:]>cl[1:-1])&((cl[2:]/cl[:-2])>(cl[2:,bm]/cl[:-2,bm])[:,None])
    if m=='TR':
        with np.load(P/'conto_TR/assi.npz') as a:
            np.testing.assert_array_equal(days,a['dates'])
            np.testing.assert_array_equal(x['names'],a['names'])
        with np.load(P/'conto_TR/barre.npz') as a:
            o,lo,hi,close,vol,div,sp,obs=np.moveaxis(a['raw'],2,0)
            assert np.all((sp==1)|~np.isfinite(sp))
            pc=a['pc'];ok=(o>0)&np.isfinite(o)&(pc>0)
            op=pd.DataFrame(np.where(ok,o,np.nan)).ffill().fillna(1).to_numpy()
            valid=(obs==1)&(vol>0)&(lo>0)&(hi>=lo)&(close>0)&(o>0)&(o<=hi+1e-6)&(o>=lo-1e-6)
            med=pd.DataFrame(np.where(valid,vol,0.)).rolling(20).median().shift().to_numpy()
            np.testing.assert_allclose(med[20:],a['med'][20:])
            conf=np.where(good,close[2:],np.nan);div=np.nan_to_num(div)
    else:
        o=x['open'][k];ok=np.isfinite(o)
        pc=np.where(np.isfinite(past),past,1.)
        op=np.where(ok,o,pc);lo=x['low'][k]
        vol=x['volume'][k];div=np.zeros_like(vol)
        med=pd.DataFrame(x['volume']).fillna(0.).rolling(20).median().shift().to_numpy()[k]
        conf=np.where(good,cl[2:],np.nan)
    local=locals()
    out={key:local[key] for key in ['op','lo','pc','ok','conf','med','div','vol','gap']}
    for key,v in out.items():np.testing.assert_array_equal(v[:,ix],d[key],err_msg=key)
    for key in ['days','mo','ud1','uneg','recovery','cooldown_rule']:out[key]=d[key]
    np.savez(U/f'{m}_mercato.npz',bm=bm,O=np.zeros((len(days),n+2),dtype=np.uint8),**out)
    print(m,len(ix),n,len(days),flush=True)
for m in sys.argv[4:] or ['TR','USA','EU']:run(m)
