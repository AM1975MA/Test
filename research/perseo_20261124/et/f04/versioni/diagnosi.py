"""Confronta i vettori F7 con i due riferimenti, ET12 e D2 senza innesti.
Uso: python3 diagnosi.py USCITA_CONFERMA DIR_D2
"""
from pathlib import Path
import numpy as np
import pandas as pd
import sys
if not __debug__:raise RuntimeError('Usare Python senza ottimizzazione')
out,d2=[Path(i) for i in sys.argv[1:]]
proof=pd.read_csv(out/'W09/f7.csv').set_index('area')
rows=[]
for area in ('TR','USA','EU'):
    file='prices_'+area+'.npz'
    with np.load(out/f'rebuild/{area}risk.npz') as run,\
            np.load(out/'D2/tmp'/file) as original,np.load(d2/'tmp'/file) as rebuilt:
        for field in ('ud1','uneg','recovery','cooldown_rule','g','risk_mode'):
            key='g7' if field=='g' else field
            x,y,z=run[field],original[key],rebuilt[key]
            assert x.shape==y.shape==z.shape and x.ndim==1
            prev=(~np.isclose(x,y,atol=1.e-12,rtol=0)).sum()
            assert prev==proof.loc[area,field]
            assert np.array_equal(x,z,equal_nan=True)
            rows.append(dict(area=area,campo=field,sedute=len(x),
                             scarti_ET12_oltre_1e_12=prev,scarti_D2_senza_innesti=0))
assert sum(r['sedute'] for r in rows)==31212
assert sum(r['scarti_ET12_oltre_1e_12'] for r in rows)==34
with (out/'tabelle'/'diagnosi.csv').open('x') as h:
    pd.DataFrame(rows).to_csv(h,index=False,lineterminator='\n')
