"""F04, calendario su tutta la catena europea. Da radice W16 predisposta con W19 e W23. Vedere LEGGIMI.md."""
from pathlib import Path
import sys, os, gc, csv, warnings
for name in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'): os.environ[name]='1'
sys.dont_write_bytecode=True
import numpy as np, pandas as pd
from types import SimpleNamespace as NS
root=Path.cwd()
piani=Path(sys.argv[2]).resolve()
import hashlib
assert hashlib.sha256(piani.read_bytes()).hexdigest()=='17bb1eacc81f86ad735599a31a0d24107fdf3fb6a5d69c9de12d896746cf8560'
output=Path(sys.argv[1]).resolve()
output.mkdir(exist_ok=True,parents=True)
sys.path.insert(0,str(root/'D2'))
sys.path.insert(0,str(root/'W19'))
import piani as p
from piani import sel,model,M,groups
warnings.filterwarnings('ignore',category=RuntimeWarning)
assert __debug__
def local():
    allrows=[]
    p.fc=sel.load_fc()
    read=pd.read_csv
    def load(f,*args,**kwargs):
        return read(piani if str(f)=='et12/dati/piani.csv' else f,*args,**kwargs)
    pd.read_csv=load
    for m in M:
        print(m,'inizio',flush=True)
        b=p.hist(m)
        p.H={m:b}
        keepfull=np.ones(b.n,dtype=bool)
        cat=p.allcat[p.allcat.market==m].reset_index(drop=True)
        for group in groups:
            keep=p.U[f'{group}_{m}_B']
            np.testing.assert_array_equal(keep,keepfull if group=='FULL' else cat[group].values)
            out=p.histplan(b,keep)
            save={}
            with np.load(p.W/f'piani/{group}/{m}_B.npz') as ref:
                for typ in ['D','NO_CLUSTER']:
                    plans,mode=out[typ]
                    cmp=ref[typ]
                    names=(plans[0,:,:2]!=cmp[0,:,:2]).any(axis=1)
                    attrs=(~np.isclose(plans[0,:,2:],cmp[0,:,2:],atol=1.e-12,rtol=0,equal_nan=True)).any(axis=1)
                    modes=mode!=ref[typ+'_mode']
                    assert m=='EU' or not (names.any() or attrs.any() or modes.any()),(group,m,typ,names.sum(),attrs.sum(),modes.sum())
                    save[typ]=plans
                    save[typ+'_mode']=mode
                    changes=np.array([not bool(plans[0,e.e,5]) for e in b.events])
                    veto=sum(plans[0,e.e,6] for e in b.events)
                    allrows.append(dict(area=m,gruppo=group,piano=typ,formazioni=len(b.events),cambi_locali=int(changes.sum()),F7_applicato=int(veto),sedute=len(b.ds),nomi_diversi=int(names.sum()),attributi_diversi=int(attrs.sum()),modalita_diverse=int(modes.sum())))
                save['I']=ref['I']
            folder=output/group
            folder.mkdir(exist_ok=True)
            np.savez_compressed(folder/f'{m}_B.npz',**save)
        # Troncamento del flusso continuo di prezzi. Eventi, maschere ed esterni condizionati.
        for year in [2021,2022,2023,2024,2025,2026]:
            cut=b.ds.searchsorted(pd.Timestamp(f'{year}-01-01'))+1
            h=cut+b.o
            a=NS(**vars(b))
            a.events=[u for u in b.events if u.h<=h]
            a.l=b.l[:h];a.lr=b.lr[:h];a.mom=b.mom[:h-1]
            a.events=[NS(**{**vars(e),'end':min(e.end,cut+1)}) for e in a.events]
            p.H[m]=a
            p.pair.cache_clear();p.fav.cache_clear()
            for group in groups:
                keep=p.U[f'{group}_{m}_B']
                got=p.histplan(a,keep)
                with np.load(output/group/f'{m}_B.npz') as ref:
                    for typ in ['D','NO_CLUSTER']:
                        plan,mode=got[typ]
                        np.testing.assert_array_equal(plan[:,b.ix<=cut],ref[typ][:,b.ix<=cut])
                        np.testing.assert_array_equal(mode[:,:cut+1],ref[typ+'_mode'][:,:cut+1])
            print(m,year,'prefisso su 31 gruppi',flush=True)
        p.pair.cache_clear();p.fav.cache_clear()
        del a,b
        p.H={}
        gc.collect()
    df=pd.DataFrame(allrows);df['tagli_ok']=6;df.to_csv(output/'locali.csv',index=False)
    print(df.groupby(['area','piano']).sum(numeric_only=True).to_string(),flush=True)
def s11():
    allrows=[]
    vals={}
    def choices(m,typ): return vals[m][typ],vals[m][typ+'_mode']
    model.choices=choices
    for group in groups:
        with np.load(root/f'W23/privato/distanze/{group}_I.npz') as f:
            for m in M:
                with np.load(output/group/f'{m}_B.npz') as q:
                    vals[m]={k:q[k] for k in q.files}
                z=model.market(m)
                z.q['dist']=f[m]
                assert z.q['dist'].shape==z.q['O'].shape
        pred=model.train(('NO_CLUSTER',0))
        with np.load(root/f'W23/privato/{group}_s11.npz') as q:
            ref=q['I']
        assert pred.shape==ref.shape
        prefix=[]
        for k in range(pd.Period('2024-01','M').ordinal,pd.Period('2026-11','M').ordinal,3):
            old=pred[:,:12].copy()
            old[old[:,10]>=k,6:9]=np.nan
            old[old[:,9]>=k+3,:9]=np.nan
            alt=model.from_pairs(old)
            test=(old[:,9]>=k)&(old[:,9]<k+3)
            np.testing.assert_allclose(alt[test,12:],pred[test,12:],atol=1e-12,rtol=0)
            prefix.append(k)
        assert len(prefix)==12
        for m in M:
            sample=pred[:,11]==M.index(m)
            out=pred[sample]
            est=np.isfinite(out[:,12:]).all(axis=1)
            flip=model.signal(model.path(m,0,'NO_CLUSTER'),pred,'C')
            flips_ref=model.signal(model.path(m,0,'NO_CLUSTER'),ref,'C')
            assert flip.shape==flips_ref.shape
            allrows.append(dict(area=m,gruppo=group,formazioni=len(out),stime=est.sum(),inversioni=flip.sum(),differenze_inversioni=(flip!=flips_ref).sum(),max_errore_etichetta=np.nanmax(abs(out[:,7]-ref[sample,7])),max_errore_stima=np.nanmax(abs(out[:,12:]-ref[sample,12:])),tagli_congiunti_ok=len(prefix)))
        np.savez_compressed(output/group/'s11.npz',I=pred)
        print(group, 'OK',np.nanmax(abs(ref-pred)),flush=True)
    df=pd.DataFrame(allrows)
    df.to_csv(output/'s11.csv',index=False)
    print(df.groupby('area').sum(numeric_only=True).to_string(),flush=True)
if __name__=='__main__':
    if 'solo_s11' not in sys.argv: local()
    if 'solo_locale' not in sys.argv: s11()
