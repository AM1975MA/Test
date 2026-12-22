"""EQ03. Eseguire da lab con i file di EQ02 verificati."""
import os
for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):
    os.environ[k]='1'
import sys
sys.path.insert(0,'stock')
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.cluster.hierarchy import linkage,cut_tree
from scipy.optimize import minimize
from scipy.special import softmax
import ranking_u94
out=Path('eq03')
tmp=Path('tmp03')
tmp.mkdir(exist_ok=True)
modes=['B','T','C','M','TC','TM','CM','TCM','TCMH']
def save(rows,name):
    pd.DataFrame(rows).to_csv(out/(name+'.csv'),index=False,float_format='%.10g')
a=np.load('tmpstock/prezzi.npz')
e=np.load('tmp/prices_USA.npz')
dates=pd.DatetimeIndex(a['dates'])
np.testing.assert_array_equal(e['dates'],a['dates'])
names=a['tickers']
n=len(names)
assert n==1000
j=list(e['tickers']).index('SPY')
c=pd.DataFrame(a['C']).ffill().to_numpy()
o=a['O']
spy=e['C'][:,j]
cal=1+np.flatnonzero(~dates.to_period('M').duplicated())
cal=cal[cal<len(dates)]
ix=cal[(cal>=127)&(cal+21<len(dates))]
test=np.flatnonzero(dates[ix].year>=2024)
assert len(test)==34 and np.isfinite(o[np.r_[ix,ix+21]]).all()
def sign(x,y):
    return ((x>0)&(y>0)).astype(int)-((x<0)&(y<0)).astype(int)
def info(cl,sp,k):
    # Nessun input di apertura, ultima chiusura k-1.
    z=cl[k-127:k]
    s=sp[k-127:k]
    rr=np.diff(np.log(z),axis=0)
    norm=rr-rr.mean(axis=0)
    norm/=np.linalg.norm(norm,axis=0)
    group=cut_tree(linkage(norm.T,method='ward'),n_clusters=40).ravel()
    cnt=np.bincount(group)[group]-1
    def others(x):
        return np.divide(np.bincount(group,weights=x)[group]-x,cnt,out=np.zeros(n),where=cnt>0)
    r5,r21,r63,r126=[z[-1]/z[-1-h]-1 for h in (5,21,63,126)]
    t=sign(r21,r63)
    g=sign(others(r21),others(r63))
    m=np.full(n,sign(s[-1]/s[-22]-1,s[-1]/s[-64]-1))
    v21=rr[-21:].std(axis=0,ddof=1)*np.sqrt(252)
    v63=rr[-63:].std(axis=0,ddof=1)*np.sqrt(252)
    # Scale prestabilite e limiti robusti, senza normalizzazione futura.
    base=np.column_stack([r5/.06,r21/.12,r63/.20,r126/.3,(v21-.4)/.3,(v63-.4)/.3,
                         (z[-1]/z.max(axis=0)-1)/.2,(r63-(s[-1]/s[-64]-1))/.20])
    return np.clip(base,-3,3),np.column_stack([t,g,m]),group,cnt
def design(B,S,H,mode):
    arr=[np.ones((*B.shape[:2],1)),B]
    for i,lev in enumerate('TCM'):
        if lev not in mode:continue
        for direction in [-1,1]:
            x=(S[:,:,i:i+1]==direction)*1.
            arr.extend([x,x*B[:,:,[2,5]]])
        for h in range(i):
            if 'TCM'[h] in mode:
                arr.append((S[:,:,i]*S[:,:,h])[:,:,None])
    if 'H' in mode:
        arr.extend([H,H*B[:,:,1:2]])
    return np.ascontiguousarray(np.concatenate(arr,axis=2))
def bins(y):
    return 3+np.sign(y).astype(int)*sum((abs(y)>=x).astype(int) for x in [.10,.20,.30])
def model(X,Y,start=None):
    f=X.shape[1]
    obs=len(X)
    def loss(w):
        A=w.reshape(f,7)
        logits=X@A
        logits-=logits.max(axis=1,keepdims=True)
        p=np.exp(logits)
        den=p.sum(axis=1)
        value=(np.log(den).sum()-np.sum(Y*logits))/obs+.005*(A[1:]**2).sum()
        p/=den[:,None]
        grad=X.T@(p-Y)/obs
        grad[1:]+=.01*A[1:]
        return value,grad.ravel()
    if start is None:
        start=np.zeros((f,7))
        start[0]=np.log(Y.mean(axis=0)+1e-8)
    opt=minimize(loss,start.ravel(),jac=True,method='L-BFGS-B',options=dict(ftol=1e-10,gtol=2e-6,maxiter=180))
    assert opt.success and max(abs(opt.jac))<5e-5,(opt.message,max(abs(opt.jac)))
    return opt.x.reshape(f,7),max(abs(opt.jac))
def score(p):
    # Probabilità di rialzo tra gli eventi di ampiezza >=10%.
    return p[:,4:].sum(axis=1)/(1-p[:,3])
def run():
    data=[info(c,spy,k) for k in ix]
    B,S,G,N=[np.stack(v) for v in zip(*data)]
    assert np.isfinite(B).all()
    Y=o[ix+21]/o[ix]-1
    labels=bins(Y)
    one=np.eye(7)[labels]
    H=np.zeros((*Y.shape,1))
    pred=np.full((len(modes),len(ix),n,7),np.nan)
    freq=np.zeros((len(ix),7))
    means=np.zeros_like(freq)
    logs=[]
    coefs={}
    for mi,mode in enumerate(modes):
        D=design(B,S,H,mode)
        coef=None
        for u,k in enumerate(ix):
            past=np.flatnonzero(ix+21<k)
            if len(past)<12 or (mi and u not in test):continue
            assert np.array_equal(past,np.arange(len(past)))
            h=len(past)
            if not mi:
                freq[u]=one[:h].mean(axis=(0,1))
                for l in range(7):
                    means[u,l]=np.clip(Y[:h][labels[:h]==l],-1,1).mean()
                assert np.isfinite(means[u]).all()
            coef,err=model(D[:h].reshape(h*n,-1),one[:h].reshape(h*n,7),coef)
            pred[mi,u]=softmax(D[u]@coef,axis=1)
            coefs[mode+'_'+str(u)]=coef
            logs.append(dict(model=mode,decision=dates[k],known=dates[k-1],last_target=dates[ix[h-1]+21],months=h,
                       first_target=dates[ix[0]+21],gradient=err,min_peers=N[u].min(),isolated=(N[u]==0).sum()))
        if not mi:
            for u,k in enumerate(ix):
                mature=np.flatnonzero((ix+21<k)&np.isfinite(pred[0,:,0,0]))
                if not len(mature):continue
                q=pred[0,mature]
                t=labels[mature]
                event=t!=3
                positive=t>3
                base=(freq[mature,4:].sum(axis=1)/(1-freq[mature,3]))[:,None]
                actual=q[:,:,4:].sum(axis=2)/(1-q[:,:,3])
                advantage=event*((positive-base)**2-(positive-actual)**2)
                H[u,:,0]=advantage.sum(axis=0)/(12+event.sum(axis=0))/.01
        print(mode,len(logs),flush=True)
    save(logs,'tempi')
    np.savez_compressed(tmp/'stime.npz',B=B,S=S,G=G,N=N,H=H,pred=pred,freq=freq,means=means,Y=Y,ix=ix,names=names)
    np.savez_compressed(tmp/'coefficienti.npz',**coefs)
    def extend(key):
        return np.column_stack([a[key],e[key][:,j]])
    with np.errstate(divide='ignore',invalid='ignore'):
        panel,log=ranking_u94.fit(ranking_u94.frame(dates,pd.Index(names),dates[cal],extend('O'),a['H'],a['L'],extend('C'),a['volume']))
    pd.testing.assert_frame_equal(log,pd.read_csv('stock/out/rank_u94.csv',parse_dates=['date','last_training_end']),atol=1e-12,rtol=1e-12)
    u94=panel.pivot(index='date',columns='ticker',values='forecast').loc[dates[ix[test]],names].to_numpy()
    assert np.isfinite(u94).all()
    np.save(tmp/'u94.npy',u94)
if __name__=='__main__':run()
