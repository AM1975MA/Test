from pathlib import Path
import numpy as np,pandas as pd,os,sys,hashlib,multiprocessing as mp
P=Path(__file__).resolve().parent
Q=P/'privato'
G=['FULL']+['%02d%s'%(i,g) for i in range(1,16) for g in 'AB']
M=['TR','USA','EU']
U=[(g,m) for g in G for m in M]
def directory(i):return P.parent/f'W{i}/privato'
def parallel(fn,items):
    with mp.get_context('fork').Pool(int(os.getenv('JOBS',5))) as pool:return pool.map(fn,items,chunksize=1)
def save(tag,df):pd.DataFrame(df).to_csv(P/(tag+'.csv'),index=False,float_format='%.11g')
def prv(tag,df):pd.DataFrame(df).to_csv(Q/(tag+'.csv.gz'),index=False,float_format='%.13g',compression=dict(method='gzip',mtime=0))
def read(tag):return pd.read_csv(Q/(tag+'.csv.gz'))
def mon(v,mo):return v[:,mo[1:]]/v[:,mo[:-1]]-1.
mod=['R','RA','L','LA','PRIMO','SECONDO','DUE']
base='R_C_F'
# Gli incrementi del modello sono misurati sui due insiemi di informazioni e viceversa.
step=[('RA','R'),('L','R'),('LA','R'),('LA','L'),('LA','RA'),('PRIMO','R'),('SECONDO','R'),('DUE','R'),('DUE','PRIMO')]
pairs=[(a+'_C_'+c,b+'_C_'+c) for a,b in step for c in ('F','R')]
pairs+=[(k+'_'+d+'_R',k+'_C_R') for k in mod+['MIX'] for d in ('K','G')]
pairs+=[('MIX_C_R','R_C_R'),('MIX_G_R','R_C_F'),('R_G_F','R_C_F'),('R_K_F','R_C_F'),('R_C_R','R_C_F')]
pairs+=[(k+'_'+h+'1',k+'_'+h+'0') for k in ['R','DUE'] for h in 'WESD']
assert len(pairs)==len(set(pairs))
def metric(v,d):
    y=(d[-1]-d[0]).days/365.2425
    rr=v[...,1:]/v[...,:-1]-1;dd=100*(v/np.maximum.accumulate(v,-1)-1.)
    cagr=100*((v[...,-1]/v[...,0])**(1/y)-1);loss=dd.min(-1)
    ds=np.minimum(0.,rr);risk=np.sqrt((ds*ds).mean(-1))
    return np.stack((cagr,loss,cagr/np.maximum(1.e-10,-loss),rr.mean(-1)*np.sqrt(252)/np.maximum(1.e-10,risk)),-1)
def leggi(g,m):
    file=Q/f'pack_{g}_{m}.npz'
    if not file.exists():
        with np.load(Q/f'run_{g}_{m}.npz') as ar:return dict(ar)
    with np.load(file) as ar:
        b=dict(ar)
    mat=b.pop('saldi')
    for k in ('grid','operativi','stress','pert'):b[k]=mat[b.pop('ix_'+k)]
    b['orders']=b.pop('elenco')[b.pop('riga')]
    return b
