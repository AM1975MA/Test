"""Verifiche di invarianza locale su copie dei prezzi e dei filtri, senza alterare il conto di riferimento."""
import os,sys
from pathlib import Path
import numpy as np,pandas as pd
a,b,inputs,out=[Path(x).resolve() for x in sys.argv[1:]]
work=Path.cwd()
for name,t in [('W10',a/'W10'),('W17',a/'W17'),('W19',a/'W19'),('D2',b/'D2')]:
    if not Path(name).exists():Path(name).symlink_to(t,target_is_directory=True)
sys.path[:0]=[str(b/'D2'),str(a/'W19')]
import piani as p
from piani import sel
reference=sel.load_fc()
original=sel.carica
rows=[]
for m in ['EU','USA','TR']:
    for variant in (['tutte_linee','intersezione_U19'] if m=='TR' else ['tutte_linee','seconda_cattura']):
        p.fc=reference.copy()
        p.pair.cache_clear();p.fav.cache_clear()
        if variant=='tutte_linee':
            p.fc['position']=1
            sel.carica=original
        elif variant=='intersezione_U19':
            sel.carica=original
            source=pd.read_csv(next(inputs.rglob('tr1846_origine.csv.gz')))
        else:
            def alternate(m,base):
                x=original(m,base=base)
                with np.load(work/f'versione2_{m}.npz') as changed:
                    for col in changed.files:x[col]=changed[col]
                return x
            sel.carica=alternate
        t=p.hist(m);p.H={m:t}
        for g in p.groups:
            keep=p.U[f'{g}_{m}_B']
            if variant=='intersezione_U19':
                keep=keep&t.names.isin(source['isin'])
            test=p.histplan(t,keep)
            with np.load(b/f'W19/privato/piani/{g}/{m}_B.npz') as f:
                for typ in ['D','NO_CLUSTER']:
                    x,mode=test[typ];ref=f[typ]
                    ids=(x[0,:,:2]!=ref[0,:,:2]).any(1)
                    weights=~np.isclose(x[0,:,2:5],ref[0,:,2:5],atol=1.e-12,rtol=0,equal_nan=True).all(1)
                    modechange=mode!=f[typ+'_mode']
                    rows.append(dict(area=m,gruppo=g,diagnosi=variant,piano=typ,formazioni=len(t.events),nomi_diversi=ids.sum(),pesi_riserva_diversi=weights.sum(),modalita_diverse=modechange.sum(),prima_divergenza=t.ds[t.ix[np.flatnonzero(ids|weights)[0]]].date() if (ids|weights).any() else ''))
        print(m,variant,'ok',flush=True)
z=pd.DataFrame(rows);z.to_csv(out/'sensibilita.csv',index=False)
print(z.groupby(['area','diagnosi']).sum(numeric_only=True).to_string())
