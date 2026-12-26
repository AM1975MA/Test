import os,sys
from pathlib import Path
import numpy as np,pandas as pd
F=Path('orig/Perseo_F29/frozen').resolve()
sys.path[:0]=[str(F),str(Path('D2').resolve())]
sys.path.append(str(Path('D2/prova').resolve()))
from rettifiche import carica
import regenerate_f7 as r
s=r.syn;u=r.native
macro=u.market.macro(Path('archive'),u.CACHE)
cache=Path('rebuild/corrected');cache.mkdir(exist_ok=True)
rows=[]
for m in s.M:
 x=carica(m);np.savez(cache/(m+'.npz'),**x)
 u.CACHE=cache
 a=pd.read_csv('rebuild/'+m+'F7.csv',parse_dates=['date','known']).set_index('date')
 z=np.load('D2/tmp/prices_'+m+'.npz')
 ref=None
 for cut in [s.END,s.CUT,s.CUT2,pd.Timestamp('2026-02-02')]:
    pack=u.prepare(m,a,macro,cut);q=pack.q
    result={}
    for c in ['ud1','uneg','recovery','cooldown_rule','g','risk_mode']:
        b=z['g7' if c=='g' else c][:len(q[c])]
        result[c]=np.sum(~np.isclose(q[c],b,atol=1.e-12,rtol=0))
        if ref is not None: np.testing.assert_array_equal(q[c],ref[c][:len(b)])
    if ref is None:
        ref=q
        np.savez('rebuild/'+m+'d2.npz',**{k:q[k] for k in result})
    print(m,cut,result,flush=True)
    rows.append(dict(area=m,cut=cut,n=len(q['g']),**result))
pd.DataFrame(rows).to_csv('W09/risk.csv',index=False)
