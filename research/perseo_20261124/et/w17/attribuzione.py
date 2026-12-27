"""Conserva calendario del selettore W16 e confronta le medesime metà W17."""
from pathlib import Path
import numpy as np,pandas as pd,sys,os
root=Path.cwd()
KEY=sys.argv[1];P=root/'W17/privato';V=P/KEY
cat=pd.read_csv(P/'universo.csv',keep_default_na=False)
s0=(root/'W17/conti.py').read_text()
# Riutilizza la stessa costruzione dei bersagli. Nessun aggiornamento del selettore.
exec(s0[s0.index("code=(root/"):s0.index("base=model.train")])
base=np.load(V/'s11.npy')
exec(s0[s0.index("body=code["):s0.index("data=[];logs=")])
baseplan=pd.read_csv(P/'FULL/scelte.csv')
rows=[]
for m in ['TR','USA','EU']:
 exec(body)
 keep=cat.loc[cat.market==m,KEY].to_numpy(bool)
 out={}
 dyn=pd.read_csv(V/'scelte.csv')
 with np.load(V/f'{m}_conti.npz') as prev, np.load(P/'FULL'/f'{m}_conti.npz') as full:
    for label,tag in [('G','graduale'),('L','libero'),('M','graduale')]:
        def picks(x):return x.loc[(x.area==m)&(x.selettore==tag),'strategia'].tolist()
        p=picks(baseplan);old=picks(dyn);assert len(p)==len(old)==34
        idx=np.array([keys.index(v) for v in p])[np.clip(mo[48:].searchsorted(np.arange(n),'right')-1,0,33)]
        lib=(control if label=='M' else original)[0]
        ids,w,mode,br,cap,shock=[np.stack([lib[key][j] for key in keys])[idx,np.arange(n)] for j in range(6)]
        assert np.r_[keep,True,True][ids[start:end]].all()
        dist=np.where(br[:,None],q['dist'],.055)
        v,o,_=conto.simula(m,ids,w,mode,dist,cap,start,end,shock=shock,intere=1,slip=10)
        err,cash=check(m,start,end,v,o,dist,1,0,15,10,0,m=='TR')
        assert keep[o['id']].all()
        out[label]=v;out[label+'_ord']=o
        year=(d[end]-d[start]).days/365.2425
        ga,gb,gc=[100*((val[-1]/val[0])**(1/year)-1) for val in [full[label],v,prev[label]]]
        assert abs((gc-ga)-((gb-ga)+(gc-gb)))<1.e-10
        rows.append([KEY,m,label,ga,gb,gc,gb-ga,gc-gb,sum(x!=y for x,y in zip(p,old)),err])
 np.savez_compressed(V/f'{m}_fisso.npz',**out)
pd.DataFrame(rows,columns='gruppo area modello pieno meta_scelte_pieno meta_scelte_proprie effetto_universo effetto_selettore mesi_diversi erroreNAV'.split()).to_csv(V/'attribuzione.csv',index=False)
