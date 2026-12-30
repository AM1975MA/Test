"""Addestramento mensile indipendente di ciascun catalogo e delle 30 metà."""
from pathlib import Path
import numpy as np,pandas as pd,sys,time
sys.path.insert(0,'f23')
from collettivo import etichette
from criteri import G
from stima24 import Pannello
m=sys.argv[1]
V=Path('sim24')/m;V.mkdir(parents=True,exist_ok=True)
Q=Path('f24/risultati');Q.mkdir(parents=True,exist_ok=True)
with np.load('sim8/'+m+'_mercato.npz') as z:e={k:z[k] for k in ('op','ok','med','pc','div','vol','days','mo','bm')}
p=Pannello(e,etichette(m));rows=[];start=time.time()
for g in G:
    model,diagnosi,traces=p.fit(g)
    if g=='FULL':
        tests=p.verifica(g,model)
        pd.DataFrame(tests,columns=['mesi','sedute','verificati']).to_csv(Q/(m+'_tagli.csv'),index=False)
        np.savez_compressed(V/'previsioni.npz',righe=np.vstack(traces))
    rows.extend(diagnosi)
    dst=V/(g+'_fit.npz');tmp=dst.with_suffix('.tmp.npz')
    np.savez_compressed(tmp,**model);tmp.replace(dst)
    print(m,g,len(diagnosi),round(time.time()-start,1),flush=True)
d=pd.DataFrame(rows);d.to_csv(V/'diagnosi.csv',index=False)
d[d.gruppo=='FULL'].to_csv(Q/(m+'_segnale.csv'),index=False,float_format='%.10g')
