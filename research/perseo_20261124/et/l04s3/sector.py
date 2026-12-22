"""Scomposizione prima della calibrazione. Dalla directory madre."""
import os,sys,zipfile
for key in ['OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS']:os.environ[key]='1'
os.environ['PERSEO_Q']='raw/ETF/Perseo_Q_Ricerca_20261213.zip'
sys.path.insert(0,'prova')
if 'all' not in sys.argv:sys.argv.append('all')
from replica import prices,features,Fit,beta,load
import numpy as np,pandas as pd
def anchors(m,names):
    with zipfile.ZipFile(os.environ['PERSEO_Q']) as q:
        x=pd.read_csv(q.open('inputs/Perseo_F29/frozen/project/u91/risultati/panieri_attivi.csv.gz'),compression='gzip')
    syms='XLK XLF XLE XLV XLI XLY XLP XLU XLB'.split() if m=='USA' else [n+'.DE' for n in 'EXV3 EXV1 EXH1 EXV4 EXH4 EXV5 EXH3 EXH9 EXV6'.split()]
    ids=names.get_indexer(x[x.market==m].set_index('symbol').loc[syms].ticker)
    assert len(set(ids))==9 and ids.min()>=0
    return ids

def center(a):
    mask=np.isfinite(a)
    return np.where(mask,a-np.nansum(a,axis=1,keepdims=True)/mask.sum(1,keepdims=True).clip(1),0.)

def sector(a,M,ref,B):
    # Prima le serie settoriali al netto del mercato, poi i differenziali.
    e=a-M*B
    z=center(e[:,ref])
    # Esposizioni stimate dalle sole 120 sedute precedenti.
    h=center(e[:120].T).T
    v=z[:120]-z[:120].mean(0)
    scale=np.sqrt(np.mean(v*v,axis=0)).clip(1e-7)
    v/=scale
    coef=np.linalg.solve(v.T@v/120+.1*np.eye(9),v.T@h/120)/scale[:,None]
    return z@coef,coef

def build(m,stop=57,short=False):
    dates,names,o,c,v=prices(m)
    o[o<=0]=np.nan;c[c<=0]=np.nan
    axes=anchors(m,names)
    f=load('forecast');f=f[f.ok&(f.market==m)]
    train=pd.read_csv('run/train_'+m+'.csv').query('k==20').set_index('j')
    orig=np.load('run/'+m+'20.npy',mmap_mode='r')
    T=dates.get_loc(train.loc[stop].date)
    if short:
        # Tengo soltanto la storia disponibile prima della prima apertura richiesta.
        o[T:]=np.nan;c[T:]=np.nan;v[T:]=0
    r=np.diff(np.log(c),axis=0,prepend=np.nan)
    models=[Fit(),Fit(),Fit()]
    preds=[];logs=[];p=0
    for j,dt in enumerate(sorted(f.date.unique())[:stop+1]):
        d=np.load(f'et165/{m}{j}.npz');ii=d['tick'];i=int(d['first']);L,N=d['yi'].shape
        day=np.arange(i,i+L)
        g=f[f.date==dt].sort_values('ticker')
        assert dates[i]==pd.Timestamp(dt) and np.array_equal(names[ii],g.ticker)
        ref=pd.Index(ii).get_indexer(axes);assert (ref>=0).all()
        _,ix,cnt=np.unique(g.family_id,return_inverse=True,return_counts=True)
        w=1/cnt[ix]
        def market(x):
            return ((np.nan_to_num(x)@w)/((np.isfinite(x)@w).clip(1)))[:,None]
        a=r[i-120:i+L,ii];M=market(a);B=beta(a[:120],M[:120])
        S,H=sector(a,M,ref,B);R=a-M*B-S
        blocks=[features(x,L) for x in (M,S,R)]
        # Le etichette entrano nella coda Fit, mai nei coefficienti correnti.
        out=day+19
        t=np.minimum(out,len(c)-1)
        y=np.log(c[t[:,None],ii]/o[day[:,None],ii])
        obs=np.logical_and.reduce([v[np.minimum(day[:,None]+h,len(c)-1),ii]>0 for h in range(20)])
        y[~obs|(out[:,None]>=len(c))]=np.nan
        mkt=market(y);e=y-mkt*B
        zs=center(e[:,ref])
        ys=zs@H
        # Senza le nove osservazioni di riferimento complete il bersaglio
        # settoriale e residuo non viene allenato per quella data.
        complete=np.isfinite(e[:,ref]).all(1)
        ys[~np.isfinite(y)|~complete[:,None]]=np.nan
        targets=[mkt,ys,e-ys]
        pp=[mod.run(day,20,*x,u) for mod,x,u in zip(models,blocks,targets)]
        if j<3:continue
        pos=orig[p:p+L*N];p+=L*N
        assert np.array_equal(pos[:,1],np.repeat(day,N)) and (pos[:,0]==j).all()
        z=np.column_stack([(pp[0]*B).ravel(),pp[1].ravel(),pp[2].ravel()])
        length=N if short and j==stop else len(z)
        np.testing.assert_allclose(z[:length,0],pos[:length,9],atol=2e-12,rtol=0)
        z[:,0]=pos[:,9]
        assert np.isfinite(z).all()
        preds.append(z[:length])
        logs.append([m,j,dt,i,i-1,N,L,*[int(mod.h[0,0]) for mod in models]])
    if not short:
        assert p==len(orig)
        np.save('priv3/signal'+m+'.npy',np.vstack(preds))
        np.save('priv3/axes'+m+'.npy',axes)
        pd.DataFrame(logs,columns='m j date first last_feature n days trainM trainS trainR'.split()).to_csv('s3/time'+m+'.csv',index=False)
    return np.vstack(preds)
if __name__=='__main__':
    for m in ['TR','EU','USA']:
        full=build(m)
        for j in [24,40,57]:
            chk=build(m,j,True)
            np.testing.assert_allclose(full[:len(chk)],chk,rtol=0,atol=2e-12)
            print(m,j,len(chk),np.max(abs(chk-full[:len(chk)])),flush=True)

