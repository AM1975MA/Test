"""L04S3. Audit della cronologia del primo stadio, escluso il punteggio.
Dalla radice di replica L04S1 con cartella prova e matrici run già generate:
python -B s3/audit_time.py > s3/audit_time.txt
La replica dei gruppi segue et165/make.py, funzioni center, group e part.
Si riusano il lettore Q e i metodi beta e features di L04S1. L'aggiornamento
della regressione e la costruzione delle etichette mature sono separati.
"""
import os
for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):
    os.environ[k]='1'
os.environ.setdefault('PERSEO_Q','raw/ETF/Perseo_Q_Ricerca_20261213.zip')
import numpy as np
import pandas as pd
import sys, hashlib
from pathlib import Path
from scipy.sparse import csr_matrix
from scipy.cluster.hierarchy import linkage, fcluster
from scipy.spatial.distance import squareform
sys.path.insert(0,str(Path('prova').resolve()))
import data
from replica import beta, features

def check_hashes():
    for part in ('groups','forecasts','pred','input'):
        items=0
        for line in Path('prova',part+'.sha256').read_text().splitlines():
            h,f=line.split()
            if part=='pred' and not f.endswith('20.npy'):continue
            if part=='input' and 'ET168' in f:continue
            if 'Perseo_Q' in f:f=os.environ['PERSEO_Q']
            with open(f,'rb') as src:assert hashlib.file_digest(src,'sha256').hexdigest()==h,f
            items+=1
        print('SHA256',part,items,flush=True)

def mean_w(r,w):
    den=(w@np.isfinite(r).astype(float).T).T
    num=(w@np.nan_to_num(r).T).T
    return num/np.where(den>0,den,np.nan),num.sum(1,keepdims=True)/den.sum(1,keepdims=True).clip(1)

def clusters(prefix,family):
    # Il prefisso finisce alla chiusura prima della prima apertura del piano.
    x=np.diff(np.log(prefix),axis=0,prepend=np.nan)
    u,code,count=np.unique(family,return_inverse=True,return_counts=True)
    wt=1/count[code]
    a,_=mean_w(x,csr_matrix((wt,(code,np.arange(len(code))))))
    z=np.nanmean(a,axis=1,keepdims=True)
    z=np.nan_to_num(z-np.nanmean(z,axis=0))
    y=np.nan_to_num(a-np.nanmean(a,axis=0))
    y-=z*((z.T@y)/(z.T@z).clip(1e-12))
    y/=np.linalg.norm(y,axis=0).clip(1e-10)
    corr=y.T@y
    d=np.sqrt(np.maximum(0,2-2*corr))
    np.fill_diagonal(d,0)
    lab=fcluster(linkage(squareform(d,checks=False),method='ward'),
                 round(np.sqrt(len(u))),criterion='maxclust')
    n=np.bincount(lab)
    large=np.flatnonzero(n>=4)
    if len(large)<2:large=np.argsort(n)[-2:]
    small=~np.isin(lab,large)
    if small.any():
        sims=np.column_stack([corr[small][:,lab==j].mean(1) for j in large])
        lab[small]=large[sims.argmax(1)]
    g=np.unique(lab,return_inverse=True)[1][code]
    return g,csr_matrix((wt,(g,np.arange(len(g))))),x[-120:]

def decompose(a,g,W,b,B,C):
    G,M=mean_w(a,W)
    G-=M*b
    return M,G,a-M*B-G[:,g]*C

def update(H,pending,o,c,v):
    # Al rinnovo sono disponibili soltanto o,c,v anteriori all'apertura.
    # Ogni osservazione viene consumata una volta, appena l'uscita è nota.
    later=[]
    last=-1
    for d,ids,pars,X in pending:
        n=int(np.searchsorted(d+19,len(c)))
        if n<len(d):
            later.append((d[n:],ids,pars,[(a[n:],s[n:]) for a,s in X]))
        if n==0:continue
        dates=d[:n,None]
        last=max(last,int(dates[-1,0])+19)
        assert last<len(c)
        y=np.log(c[dates+19,ids]/o[dates,ids])
        for h in range(20):y[~(v[dates+h,ids]>0)]=np.nan
        for h,(a,s),t in zip(H,X,decompose(y,*pars)):
            z=(t/s[:n]/np.sqrt(20)).ravel()
            good=np.isfinite(z)
            Z=np.c_[np.ones(good.sum()),a[:n].reshape(-1,11)[good],z[good].clip(-5,5)]
            h+=Z.T@Z
    return later,last

def predict(h,a,s):
    A=h/h[0,0]
    m=A[0,1:12]
    V=A[1:12,1:12]-np.outer(m,m)
    sd=np.sqrt(V.diagonal().clip(1e-12))
    w=np.linalg.solve(V/np.outer(sd,sd)+.01*np.eye(11),(A[1:12,12]-m*A[0,12])/sd)
    return (A[0,12]+((a-m)/sd)@w)*s*np.sqrt(20)

def window(history):
    # Un solo ingresso, 120 rendimenti disponibili e segnaposto muto.
    return features(np.vstack([history[-120:],np.full((1,history.shape[1]),np.nan)]),1)

def verify(m,F):
    days,names,o,c,v=data.prices(m)
    c[c<=0]=np.nan
    o[o<=0]=np.nan
    assert days.is_monotonic_increasing and days.is_unique
    plans=sorted(F.date.unique())
    assert len(plans)==58
    arr=np.load(f'run/{m}20.npy',mmap_mode='r')
    original=np.load(f'et172/{m}20.npy',mmap_mode='r')
    assert np.array_equal(arr[np.searchsorted(arr[:,0],24):],original,equal_nan=True)
    log=pd.read_csv(f'run/train_{m}.csv').query('k==20').set_index('j')
    assert list(log.index)==list(range(3,58))
    H=np.zeros((3,13,13))
    pending=[]
    errors=np.zeros(4)
    count=pos=ng=nd=0
    prev=None
    for j,date in enumerate(plans):
        f=F[F.date==date].sort_values('ticker')
        i=days.get_loc(date)
        ids=names.get_indexer(f.ticker)
        assert min(ids)>=0 and len(set(ids))==len(ids) and f.family_id.notna().all()
        g,W,past=clusters(c[:i,ids],f.family_id.to_numpy())
        with np.load(f'et165/{m}{j}.npz') as p:
            L,N=p['yi'].shape
            assert np.array_equal(ids,p['tick']) and N==len(ids) and i==int(p['first'])
            assert np.array_equal(g,p['g']),(m,j,'gruppi')
            assert np.array_equal(W.toarray().sum(1),p['weights'])
        assert prev is None or prev==i
        prev=i+L
        ng+=N
        count+=1
        pending,last=update(H,pending,o[:i],c[:i],v[:i])
        if j>=3:
            assert last==i-1
            assert np.array_equal(H[:,0,0],log.loc[j,['trainM','trainG','trainR']].to_numpy())
        # I coefficienti della scomposizione restano fissi per tutto il piano.
        G,M=mean_w(past,W)
        b=beta(G,M)
        G-=M*b
        B=beta(past,M)
        C=beta(past-M*B,G[:,g])
        pars=(g,W,b,B,C)
        daily=[]
        for d in range(i,i+L):
            # Nessun prezzo all'apertura d o successivo entra nei descrittori.
            history=np.diff(np.log(c[d-121:d,ids]),axis=0)
            daily.append([window(h) for h in (*decompose(history,*pars),history)])
        X=[tuple(np.concatenate(x,axis=0) for x in zip(*seq)) for seq in zip(*daily)]
        pending.append((np.arange(i,i+L),ids,pars,X[:3]))
        if j<3:continue
        rows=arr[pos:pos+N*L]
        assert np.all(rows[:,0]==j) and np.array_equal(rows[:,1],np.repeat(np.arange(i,i+L),N))
        assert np.array_equal(rows[:,2],np.tile(ids,L)) and np.array_equal(rows[:,3],np.tile(g,L))
        P,Q,R=[predict(h,*x) for h,x in zip(H,X)]
        actual=np.column_stack([t.ravel() for t in (P*B,Q[:,g]*C,R,X[3][1])])
        ref=rows[:,[9,10,11,4]]
        assert np.isfinite(actual).all() and np.isfinite(ref).all()
        errors=np.maximum(errors,np.max(np.abs(actual-ref),axis=0))
        assert max(errors)<1e-10,(m,j,errors)
        pos+=N*L
        nd+=L
    assert pos==len(arr)
    print(m,'ET165 piani',count,'assegnazioni esatte',ng,'ET172 j24-57 righe identiche',len(original),flush=True)
    print(m,'primo stadio j3-57 rinnovi',len(log),'giorni',nd,'righe',pos,
          'scarti massimi M G R sigma60',*(format(x,'.8g') for x in errors),flush=True)

if __name__=='__main__':
    if not __debug__:raise SystemExit('Non usare python -O')
    check_hashes()
    F=data.load('forecast')
    for m in ['USA','EU','TR']:verify(m,F[F.ok & (F.market==m)])
    print('Audit su universo e famiglie ET119 congelati e storico Q corretto.')
    print('Non certifica composizioni puntuali storiche o disponibilità originaria delle correzioni.')
