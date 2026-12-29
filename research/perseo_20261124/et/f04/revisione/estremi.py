"""Diagnosi sui massimi o minimi mancanti delle barre rettificate EU."""
import numpy as np,pandas as pd,sys
from pathlib import Path
assert __debug__
out=[]
for lag,P in enumerate(map(Path,sys.argv[1:3]),1):
    with np.load(P/'esiti/EU_nav.npz') as z:days=z['days']
    with np.load(P/'D2/inputs/Perseo_F29/frozen/corrette/EU.npz') as z:
        dt=z['dates'].searchsorted(days)
        np.testing.assert_array_equal(z['dates'][dt],days)
        v,h,l,o,c=(z[k][dt] for k in ['volume','high','low','open','close'])
    miss_high=(v>0)&(o>0)&np.isnan(h)
    miss_low=(v>0)&(o>0)&np.isnan(l)
    assert not (miss_low & miss_high).any()
    assert np.array_equal(miss_low|miss_high, (v>0)&(o>0)&~((l>0)&(h>=l)&(c>0)))
    s,j=np.where(miss_low)
    with np.load(P/'esiti/EU_ordini.npz') as z:
        for key in z.files:
            g,sc,tipo,ramo=key.replace('cap_rit', 'centrale').split('_',3)
            if tipo!='prenotata':continue
            f=z[key]
            ix=f['day'],f['id']
            # Posizioni al termine degli ordini di apertura, prima di eventuali stop.
            # Il conteggio include posizioni in attesa di uscita, non prova stop evitati.
            opening=f[f['stop']==0]
            exposed=sum(np.sum(opening['qty'][(opening['day']<=day)&(opening['id']==name)])>0
                for day,name in zip(s,j))
            out.append(dict(ritardo=lag,scenario=sc,universo='intero' if g=='FULL' else 'meta',
                ramo=ramo,ordini_senza_massimo=miss_high[ix].sum(),ordini_senza_minimo=miss_low[ix].sum(),
                stop_senza_minimo=(miss_low[ix]&(f['stop']>0)).sum(),posizioni_senza_minimo=exposed))
a=pd.DataFrame(out).groupby(['ritardo','scenario','universo','ramo']).sum()
assert a.ordini_senza_massimo.sum()+a.ordini_senza_minimo.sum()==20
a.to_csv(Path(sys.argv[3])/'estremi_EU.csv')
print(a[a.sum(axis=1)>0].to_string())
print(a.groupby(['ritardo','universo']).sum().to_string())
