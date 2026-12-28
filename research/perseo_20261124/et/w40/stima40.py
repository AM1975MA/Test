"""Calibrazione temporale su previsioni realmente emesse. Una data pesa uno."""
from pathlib import Path
import numpy as np,pandas as pd,os,multiprocessing as mp,sys
P=Path(__file__).resolve().parent
Q=P/'privato'
R=P.parent/'W39';S=R/'privato'
sys.path.insert(0,str(R))
from stima39 import fit
def salva(k,x,columns=None):pd.DataFrame(x,columns=columns).to_csv(P/(k+'.csv'),index=False,float_format='%.11g')
def priv(k,x):pd.DataFrame(x).to_csv(Q/(k+'.csv.gz'),index=False,float_format='%.14g',compression=dict(method='gzip',mtime=0))
def calibra(raw,ix,mo,train,y):
    # Le tre colonne sono cassa, alternativa a 21 sedute, alternativa con forza a 63.
    adj=raw.copy();err=np.zeros_like(raw);age=np.zeros(len(ix),int);log=[]
    valid=train&np.isfinite(raw).all(-1)&np.isfinite(y).all(-1)
    for start,en in zip(mo,mo[1:]):
        z=(ix>=start)&(ix<en)
        last=ix.searchsorted(start-13,side='right')
        dates=np.flatnonzero(valid[:last].any(1))[-52:]
        n=len(dates);age[z]=n
        if n<13:continue
        assert ix[dates[-1]]+8<=start-5
        a,c=np.where(valid[dates]);w=1./valid[dates].sum(1)[a,None]/n
        assert abs(w.sum()-1)<1.e-10
        x=raw[dates[a],c];r=y[dates[a],c]
        mx=(x*w).sum(0);mr=(r*w).sum(0)
        var=((x-mx)**2*w).sum(0);cov=((x-mx)*(r-mr)*w).sum(0);mse=((x-r)**2*w).sum(0)
        b=np.clip(cov/np.maximum(var+mse/n,1.e-16),0,1)
        alpha=(mr-b*mx)*n/(n+26)
        adj[z]=alpha+raw[z]*b;err[z]=mse**.5
        log.append([start,ix[dates[-1]]+8,n,*b,*alpha,*mse**.5])
    return adj,err,age,np.asarray(log).reshape(-1,12)
def Xdata(x,z,weights):
    X=np.zeros((*x.shape[:2],3,18));X[:,:,:,:11]=x[:,:,None,:];X[:,:,1:,11:]=z[:,None,:,:]
    X[...,0]=weights[:,:,None]
    return X
def stima(X,ok,train,ix,mo,y):
    r,b,l=fit(X,ok,train,ix,mo,y)
    adj,err,age,log=calibra(r,ix,mo,train,y)
    return r,adj,err,age,b,l,log
def verificata(X,ok,train,ix,mo,y):
    allr=stima(X,ok,train,ix,mo,y)
    cut=mo[48];n=sum(ix<cut)
    part=y[:n].copy();part[ix[:n]+8>=cut]=np.nan
    small=stima(X[:n],ok[:n],train[:n],ix[:n],mo[:49],part)
    for j,(aa,bb) in enumerate(zip(allr,small)):
        np.testing.assert_equal(aa[:n] if j<4 else (aa[:48] if j==4 else aa[aa[:,0]<cut]),bb)
    return allr
def go(path):
    g,m=path.stem.split('_')[1:]
    with np.load(path) as a:
        x,z,ix,mo,pesi,use,held,y=[a[t] for t in 'X Z ix mo pesi use held y'.split()]
    with np.load(S/f'pred_{g}_{m}.npz') as ar:
        past=ar['fore'][:,0];choices=ar['scelte'][:,0]
    cache={};estimate=[];logs=[];logs2=[];counts=[]
    for j in range(8):
        ok=(pesi[j]>0)&use;train=ok&~held[j]
        X=Xdata(x,z,pesi[j]);assert np.isfinite(X).all()
        key=(pesi[j].tobytes(),train.tobytes(),y[j][train].tobytes())
        if key not in cache:cache[key]=verificata(X,ok,train,ix,mo,y[j])
        r,adj,err,age,b,l,log=cache[key]
        np.testing.assert_equal(r,past[j]);np.testing.assert_equal(b,choices[j])
        assert (l[:,0]-l[:,1]>=5).all() and (log[:,0]-log[:,1]>=5).all()
        estimate.append([r,adj,err]);counts.append(age)
        logs.extend([[j,*row] for row in l]);logs2.extend([[j,*row] for row in log])
    l=np.array(logs);log=np.array(logs2)
    np.savez_compressed(Q/f'pred_{g}_{m}.npz',v=estimate,age=counts,fit=l,cal=log,ix=ix,mo=mo,
        y=y[4],ids=aids(path),app=use&(pesi[4]>0)&~held[4])
    row=[m,g,len(cache),len(l),len(log),int((l[:,1]-l[:,2]).min()),int((log[:,1]-log[:,2]).min()),int(l[:,3].min()),int(log[:,3].min()),np.isfinite(past).sum()]
    print(*row,flush=True)
    return row
def aids(path):
    with np.load(path) as a:return np.column_stack([a['ids'],a['alt']])
if __name__=='__main__':
    files=sorted(S.glob('dati_*.npz'));assert len(files)==93
    with mp.get_context('fork').Pool(int(os.getenv('JOBS',6))) as pool:
        out=pool.map(go,files,chunksize=1)
    salva('stima',out,'area gruppo distinte stime calibrazioni gap_fit gap_cal date_fit date_cal confronti'.split())
