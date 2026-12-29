"""Verifica di completezza delle finestre di validazione, senza nuove stime."""
from pathlib import Path
import numpy as np,pandas as pd,sys
assert __debug__
R,O=map(Path,sys.argv[1:3])
O.mkdir(exist_ok=True,parents=True)
rows=[]
for m in ('TR','USA','EU'):
    ranks=pd.read_csv(R/f'{m}_ranking.csv')
    for g,fr in ranks.groupby('gruppo',sort=False):
        with np.load(R/f'{m}_{g}_fit.npz') as z:
            t=z['t'];h=z['h'];uso=z['uso']
        assert np.all(fr.modello.values.reshape(-1,21)[:,[0,6,12]]==['R','R_12','R_reg'])
        eligible=np.isfinite(fr[['IC','qualita']].values.reshape(-1,21,2)[:,:18]).all(2)
        original=eligible[:,[0,6,12]].all(1)
        complete=eligible.all(1)
        less=0
        for j,k in enumerate(t):
            t0=(h+26<=h[j])
            np.testing.assert_array_equal(np.flatnonzero(uso[j]),t[t0&complete][-12:])
            less+=int(not np.array_equal(t[t0&complete][-12:],t[t0&original][-12:]))
        rows.append(dict(area=m,gruppo=g,revisioni=len(t),mature=int(t0.sum()),disponibili_base=int((t0&original).sum()),
            disponibili_comuni=int((t0&complete).sum()),escluse_da_estensioni=int((t0&original&~complete).sum()),
            finestre_con_date_diverse=less))
pd.DataFrame(rows).to_csv(O/'disponibilita.csv',index=False)
