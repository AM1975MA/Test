"""Verifica L04S3 delle sole previsioni, dalla radice di replica.
python -B s3/audit_pred.py > s3/audit_pred.txt
Nessun richiamo a sector.py o tails.py. Q, beta e features come L04S1,
regressione iniziale come nell'audit dei prefissi. I rendimenti realizzati
sono letti per i soli addestramenti maturi. Nessun punteggio di test.
"""
import os
for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):
    os.environ[k]='1'
from audit_time import data,beta,features,predict
import numpy as np
import pandas as pd
import zipfile,warnings
from scipy.special import expit
from scipy.optimize import root
from scipy.linalg import lstsq

def axes(m,names):
    with zipfile.ZipFile(os.environ['PERSEO_Q']) as q:
        p='inputs/Perseo_F29/frozen/project/u91/risultati/panieri_attivi.csv.gz'
        meta=pd.read_csv(q.open(p),compression='gzip')
    syms=('XLK XLF XLE XLV XLI XLY XLP XLU XLB'.split() if m=='USA' else
          [u+'.DE' for u in 'EXV3 EXV1 EXH1 EXV4 EXH4 EXV5 EXH3 EXH9 EXV6'.split()])
    ids=names.get_indexer(meta[meta.market==m].set_index('symbol').loc[syms].ticker)
    assert min(ids)>=0 and len(set(ids))==9
    return ids

def market(a,w):
    den=(np.isfinite(a)@w).clip(1)
    return (np.nan_to_num(a)@w/den)[:,None]

def centered(a):
    mask=np.isfinite(a)
    mu=np.nansum(a,axis=1)/np.maximum(mask.sum(axis=1),1)
    return np.nan_to_num(a-mu[:,None])

def decompose(a,pars):
    w,ref,B,H=pars
    M=market(a,w)
    E=a-M*B
    S=centered(E[:,ref])@H
    return M,S,E-S

def mature(queue,stats,o,c,v):
    # l'ultima chiusura del prefisso è la vigilia del rinnovo.
    left=[]
    for days,ids,pars,X in queue:
        mature=days+19<len(c)
        if not mature.all():
            left.append((days[~mature],ids,pars,[(a[~mature],s[~mature]) for a,s in X]))
        if not mature.any():continue
        d=days[mature,None]
        y=np.log(c[d+19,ids]/o[d,ids])
        for h in range(20):y[~(v[d+h,ids]>0)]=np.nan
        M,S,R=decompose(y,pars)
        ok=np.isfinite(y)&np.isfinite(y[:,pars[1]]).all(axis=1,keepdims=True)
        S[~ok]=np.nan
        R[~ok]=np.nan
        for H,(a,s),t in zip(stats,X,(M,S,R)):
            valid=np.isfinite(t)
            z=(t/s[mature]/np.sqrt(20))[valid]
            A=np.c_[np.ones(len(z)),a[mature][valid],z.clip(-5,5)]
            H+=A.T@A
    return left

def first_stage(m,F,arr,pr):
    cal,names,o,c,v=data.prices(m)
    c[c<=0]=np.nan
    o[o<=0]=np.nan
    ax=axes(m,names)
    assert np.array_equal(pr['axes'],ax)
    times=pd.read_csv(f's3/time{m}.csv').set_index('j')
    signals=np.load(f'priv3/signal{m}.npy',mmap_mode='r')
    queue=[]
    stats=np.zeros((3,13,13))
    errors=np.zeros(3)
    keep=[];p01=[];pos=0
    for j,(date,tbl) in enumerate(F.groupby('date',sort=True)):
        with np.load(f'et165/{m}{j}.npz') as z:
            tick=z['tick'];L,N=z['yi'].shape
        i=cal.get_loc(date)
        ref=pd.Index(tick).get_indexer(ax)
        assert np.all(ref>=0)
        f=tbl.sort_values('ticker').reset_index(drop=True)
        assert np.array_equal(names[tick],f.ticker)
        w=1/f.groupby('family_id').ticker.transform('size').to_numpy()
        # Ridge dei differenziali con minimi quadrati aumentati e 120 sedute.
        a=np.diff(np.log(c[i-121:i,tick]),axis=0)
        M=market(a,w)
        B=beta(a,M)
        E=a-M*B
        Z=centered(E[:,ref])
        sd=Z.std(0).clip(1e-7)
        design=np.vstack([(Z-Z.mean(0))/sd,np.sqrt(12)*np.eye(9)])
        rhs=np.vstack([centered(E.T).T,np.zeros((9,N))])
        H=lstsq(design,rhs,lapack_driver='gelsy')[0]/sd[:,None]
        pars=(w,ref,B,H)
        queue=mature(queue,stats,o[:i],c[:i],v[:i])
        # Rendimenti fino alla vigilia dell'ultimo ingresso del piano.
        # features è già stata verificata su finestre giornaliere in audit_time.
        prices=c[i-121:i+L-1,tick]
        series=decompose(np.diff(np.log(prices),axis=0),pars)
        X=[features(np.vstack([r,np.zeros((1,r.shape[1]))]),L) for r in series]
        queue.append((np.arange(i,i+L),tick,pars,X))
        if j<3:continue
        assert np.array_equal(stats[:,0,0],times.loc[j,['trainM','trainS','trainR']].to_numpy())
        assert i==times.loc[j,'first'] and i-1==times.loc[j,'last_feature']
        P,S,R=[predict(h,*x) for h,x in zip(stats,X)]
        actual=np.column_stack([r.ravel() for r in (P*B,S,R)])
        diff=np.abs(actual-signals[pos:pos+len(actual)]).max(axis=0)
        assert np.all(diff<1e-9),(m,j,diff)
        errors=np.maximum(errors,diff)
        # Rotazione indipendente, una sola linea per famiglia selezionata.
        families=list(f.groupby('family_id',sort=True).indices.values())
        n=len(families);k=min(n,80)
        for t in range(L):
            shift=j*31+t
            for z in range(k):
                members=families[(((2*z+1)*n)//(2*k)+shift)%n]
                keep.append(pos+t*N+members[shift%len(members)])
        if j>=24:p01.extend(range(pos,pos+N))
        pos+=L*N
    keep=np.sort(keep)
    p01=np.array(p01)
    assert pos==len(arr)==len(signals)
    assert np.array_equal(arr[:,9],signals[:,0])
    assert np.array_equal(keep,pr['keep']) and np.array_equal(p01,pr['idx'])
    assert np.array_equal(pr['msr'],signals[p01]) and np.array_equal(pr['mgr'],arr[p01,9:12])
    print(m,'MSR righe',pos,'scarti massimi M S R',*(format(x,'.8g') for x in errors),
          'campione a rotazione',len(keep),'ingressi P01',len(p01),flush=True)
    return signals,keep,p01

def logistic(X,T,y,D):
    # Radice delle equazioni di ottimo con MINPACK e derivate numeriche.
    _,code,count=np.unique(D,return_inverse=True,return_counts=True)
    w=1./(count[code]*len(count))
    if X.shape[1]==0:return np.repeat(np.average(y,weights=w),len(T))
    u=np.average(X,axis=0,weights=w)
    sd=np.sqrt(np.average((X-u)**2,axis=0,weights=w)).clip(1e-7)
    a=np.c_[np.ones(len(X)),np.clip((X-u)/sd,-6,6)]
    t=np.c_[np.ones(len(T)),np.clip((T-u)/sd,-6,6)]
    def grad(b):
        g=a.T@(w*(expit(a@b)-y))
        g[1:]+=.02*b[1:]
        return g
    r=root(grad,np.zeros(a.shape[1]),method='hybr',tol=1e-10)
    assert np.max(np.abs(r.fun))<1e-9,r.message
    return expit(t@r.x)

def verify(m,F):
    arr=np.load(f'run/{m}20.npy',mmap_mode='r')
    pr=dict(np.load(f'priv3/pred{m}.npz'))
    signals,keep,idx=first_stage(m,F,arr,pr)
    log=pd.read_csv(f's3/log{m}.csv').set_index('j')
    assert list(log.index)==list(range(24,58))
    assert pr['pq'].shape==(len(idx),2,8,2)
    errors=np.zeros(2)
    for j in log.index:
        test=arr[idx,0]==j
        ii=idx[test]
        cut=int(arr[ii[0],1])
        assert (arr[ii,1]==cut).all() and cut==log.loc[j,'cutoff']
        # La prima riga non matura ha ingresso alla data cut-19.
        prefix=np.searchsorted(arr[:,1],cut-19)
        yc=arr[:prefix,8]
        tr=keep[keep<prefix]
        tr=tr[np.isfinite(yc[tr])]
        D=arr[tr,1].astype(int)
        y=np.expm1(yc[tr])
        ext=(y>=.03)|(y<=-.03)
        assert D.max()+19==log.loc[j,'last_exit']<cut
        assert np.array_equal(log.loc[j,['train','extreme','n']].to_numpy(),[len(y),ext.sum(),len(ii)])
        for k,signal in enumerate((signals,arr[:,9:12])):
            def design(rows):
                vol=arr[rows,4].clip(1e-5,.2)
                return np.c_[signal[rows]/(vol[:,None]*np.sqrt(20)),np.log(vol)].clip(-10,10)
            a,t=design(tr),design(ii)
            for mask in range(8):
                cols=np.flatnonzero([mask&1,mask&2,mask&4])
                cp=np.append(cols,3)
                p=logistic(a[:,cp],t[:,cp],ext,D)
                q=logistic(a[ext][:,cols],t[:,cols],y[ext]>0,D[ext])
                if mask==0:assert abs(q[0]-log.loc[j,'q0'])<1e-12
                diff=np.abs(np.c_[p,q]-pr['pq'][test,k,mask]).max(axis=0)
                assert np.all(diff<1e-7),(m,j,k,mask,diff)
                errors=np.maximum(errors,diff)
    print(m,'calibrazioni P01',len(log),'sistemi 2 sottoinsiemi 8 probabilità',pr['pq'].size,
          'scarti massimi p q',*(format(x,'.8g') for x in errors),flush=True)

if __name__=='__main__':
    if not __debug__:raise SystemExit('Non usare python -O')
    warnings.filterwarnings('ignore',message='Degrees of freedom <= 0 for slice',category=RuntimeWarning)
    F=data.load('forecast')
    for m in ['USA','EU','TR']:verify(m,F[F.ok & (F.market==m)])
