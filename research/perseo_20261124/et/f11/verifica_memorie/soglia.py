"""Localizzare le sostituzioni associate a voti nulli, senza ricalcolare i conti."""
from pathlib import Path
import numpy as np,pandas as pd,sys
assert __debug__
R,F,O=map(Path,sys.argv[1:4])
rows=[]
for m in ('TR','USA','EU'):
    files=sorted(R.glob(f'{m}_*_fit.npz'))
    assert len(files)==31
    for f in files:
        g=f.stem.split('_')[1]
        with np.load(f) as z:
            w,v,t,gates=z['selezione'],z['voti'],z['t'],z['via']
            for i in np.flatnonzero(z['audit'][:,4]>=6):
                for j,k in [(1,'P'),(2,'P0')]:
                    ic,q=v[i,w[i,j]]
                    if abs(min(ic,q))>=1e-12:continue
                    with np.load(R/f'{m}_piani.npz') as pl,np.load(F/f'{m}_mercato.npz') as market:
                        a,b=market['mo'][t[i]:t[i]+2]+1
                        # S mantiene i titoli iniziali di J, con eventuali variazioni di esposizione.
                        changed=pl[g+'_'+k+'_ids'][a:b,1]!=pl[g+'_S_ids'][a:b,1]
                        rows.append(dict(area=m,gruppo=g,regola=k,t=t[i],data=str(market['days'][a])[:10],
                                         IC=ic,qualita=q,attivo=gates[i,j-1],sostituzioni=changed.sum()))
pd.DataFrame(rows).to_csv(O/'soglie.csv',index=False,float_format='%.12g')
