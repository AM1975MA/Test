"""F03, diagnostica EU successiva alla verifica delle due maschere originali."""
from pathlib import Path
import sys,os
for var in ['OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS']:os.environ[var]='1'
sys.dont_write_bytecode=True
import pandas as pd,numpy as np
root=Path.cwd()
dest=Path(sys.argv[1]).resolve()
sys.path.insert(0,str(root/'D2'))
sys.path.insert(0,str(root/'W19'))
import piani as p
from piani import sel
p.fc=sel.load_fc()
def storico(m,fam,names):
    raw=pd.concat(pd.read_csv(k) for k in sorted((sel.F/'project/u76/results'/m).glob('CANDIDATI_*.csv.gz')))
    t=raw[raw.eligible & raw['rank'].notna() & raw.ticker.isin(names)].copy()
    return {dt:names.get_indexer(g.sort_values(['rank','ticker']).ticker) for dt,g in t.groupby(t.date.str[:7])}
sel.ranks=storico
m='EU'
b=p.hist(m)
p.H={m:b}
rows=[]; full=[]
for g in p.groups:
    keep=p.U[f'{g}_{m}_B']
    alt=p.histplan(b,keep)
    with np.load(dest/g/f'{m}_B.npz') as q:
        for typ in ['D','NO_CLUSTER']:
            a,mode=alt[typ]
            r=q[typ]
            neq=(a[0,:,:2]!=r[0,:,:2]).any(axis=1)
            w=(a[0,:,2:5]!=r[0,:,2:5]).any(axis=1)
            cf=a[0,:,7]!=r[0,:,7]
            dm=mode!=q[typ+'_mode']
            date=b.ds[b.ix[np.flatnonzero(neq)[0]]].date() if neq.any() else ''
            if g=="FULL":
                for i in np.flatnonzero(cf|w|neq):
                    full.append((typ,b.ds[b.ix[i]].date(),int(neq[i]),int(r[0,i,7]),int(a[0,i,7]),int(r[0,i,4]),int(a[0,i,4])))
            rows.append([g,typ,len(b.events),neq.sum(),w.sum(),cf.sum(),dm.sum(),date])
z=pd.DataFrame(rows,columns='gruppo piano formazioni nomi_diversi pesi_o_riserva_diversi conferme_diverse sedute_modalita_diversa prima_divergenza_nomi'.split())
z.to_csv(dest/'calendario_EU.csv',index=False)
print(z.groupby('piano').sum(numeric_only=True).to_string())
print(z[z.nomi_diversi>0].head(6).to_string())

pd.DataFrame(full,columns='piano data nomi_diversi conferma_F29 conferma_U76 riserva_F29 riserva_U76'.split()).to_csv(dest/'calendario_FULL.csv',index=False)
