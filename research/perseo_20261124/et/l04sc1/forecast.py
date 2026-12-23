"""L04SC1. Forecasts from the month-specific eligible set. No test outcomes read from S4."""
import os
for k in ['OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS']:os.environ[k]='1'
import numpy as np,pandas as pd,io,zipfile,sys,warnings
from scipy.special import expit
from scipy.stats import rankdata
from sklearn.ensemble import HistGradientBoostingClassifier
from pathlib import Path
out=Path('privsc');out.mkdir(exist_ok=True)
labels=['S','R','Conf','V','H','O','N','P','Logit','Boost','Mix','S2Mix','SMix']
def prices(m):
 with zipfile.ZipFile('data/ETF/Perseo_Q_Ricerca_20261213.zip') as z:
    d=np.load(io.BytesIO(z.read('inputs/Perseo_F29/frozen/corrette/'+m+'.npz')))
    days=pd.DatetimeIndex(d['dates']);names=pd.Index(d['names'])
    o,c,v=[d[k].astype(float) for k in ['open','close','volume']]
    if m!='USA':
        t,u=[pd.read_csv(z.open('prova/data/'+n+'.csv'),float_precision='round_trip') for n in ('d_variazioni','d_ottobre_locale')]
        a=pd.concat([t,u[u.market.eq('TR')]]).query('market==@m')
        i=days.get_indexer(pd.to_datetime(a.day));j=names.get_indexer(a.ticker)
        assert min(i)>=0 and min(j)>=0
        c[i,j]=a.close.values;ok=a.uso.values=='scambi'
        v[i[ok],j[ok]]=a.volume.values[ok];o[i[ok],j[ok]]=a.open.values[ok]
    c[c<=0]=np.nan;o[o<=0]=np.nan
    return days,names,o,c,v
def sgnrank(v):return (rankdata(abs(v))-.5)*np.sign(v)/len(v)
def features(o,c,v):
 # Arrays end at yesterday. Only 252 completed returns are accessible.
 assert len(c)==253
 a=np.log(c);r=np.diff(a,axis=0)
 def ret(k):return a[-1]-a[-1-k]
 def sd(k):return np.nanstd(r[-k:],axis=0).clip(1e-6)
 def mean(x):return np.nanmean(x,axis=0)
 def freq(x):return mean(np.where(np.isfinite(x),x>0,np.nan))
 def ordering(x):
    # Correlation with chronological position.
    z=x-mean(x);h=np.linspace(-1,1,len(x))[:,None]
    return mean(z*h)/np.nanstd(x,axis=0).clip(1.e-6)
 z=((r[-60:]-mean(r[-60:]))/sd(60)).clip(-8,8)
 V=[sd(10)/sd(60),sd(20)/sd(120),mean(z**3),mean(z**4),mean(np.minimum(r[-20:],0)**2)/mean(r[-20:]**2).clip(1e-12)]
 H=[a[-1]-np.nanmax(a[-k:],axis=0) for k in [63,252]]+[(ret(126)-ret(20))/sd(120),ret(63)/sd(60),freq(r[-63:])]
 O=[ordering(r[-20:]),ordering(r),-ret(5)/sd(60),-ret(20)/sd(60),(ret(5)*4-ret(20))/sd(60)]
 day=np.log(c[1:]/o[1:]);night=r-day
 day[v[1:]<=0]=np.nan;night[v[1:]<=0]=np.nan
 N=[mean(x[-k:])/sd(60) for x in [night,day] for k in (20,63)]+[freq(night[-20:])-freq(day[-20:])]
 b=r[-120:];b=np.nan_to_num(b-mean(b));b/=np.linalg.norm(b,axis=0).clip(1e-9)
 rho=b.T@b;np.fill_diagonal(rho,-2)
 ix=np.argpartition(-rho,9,axis=1)[:,:10]
 def peer(k):return np.nanmean(ret(k)[ix],axis=1)
 P=[freq(ret(k)[ix].T) for k in [5,20,63]]+[(peer(20)-ret(20))/sd(60),peer(63)/sd(60)]
 q=np.array(V+H+O+N+P).T
 missing=~np.isfinite(q);q[missing]=np.nan
 q=np.where(missing,np.nan_to_num(np.nanmedian(q,axis=0)),q)
 return (rankdata(q,axis=0)-.5)*2/len(q)-1,missing.sum()
def history(m):
 dates,names,o,c,v=prices(m)
 ref=np.load('priv2/'+m+'.npz');x=ref['X'];assert np.array_equal(ref['names'],names)
 base=np.load('priv4/'+m+'.npz');assert np.array_equal(base['keys'],x[:,[1,-1]])
 log=pd.read_csv('s3/log'+m+'.csv');assert (log.last_exit<log.cutoff).all()
 seq=[]
 for j in range(3,58):
    d=np.load(f'et165/{m}{j}.npz');ids=d['tick'];i=int(d['first'])
    assert len(set(ids))==len(ids) and i>=253
    if j>=24:
        t=j-24;mask=x[:,-1]==t
        assert np.array_equal(x[mask,1],ids) and (base['day'][mask]==i).all()
        assert str(dates[i].date())==ref['dates'][t] and log.cutoff[t]==i
    with warnings.catch_warnings():
        warnings.simplefilter('ignore',RuntimeWarning)
        X,nmiss=features(*(a[i-253:i,ids] for a in [o,c,v]))
    assert np.isfinite(X).all()
    seq.append((i,ids,X,nmiss))
 assert all(p[0]<q[0] for p,q in zip(seq,seq[1:]))
 return seq,o,c,v,base,ref
def matured(o,c,v,i,ids,cut):
 assert i+19<cut
 y=c[i+19,ids]/o[i,ids]-1
 y[~(v[i:i+20,ids]>0).all(0)]=np.nan
 return y
def logit(X,y,w,Q):
 x=np.c_[np.ones(len(X)),X];b=np.zeros(x.shape[1]);pen=np.r_[0,np.full(X.shape[1],.05)]
 for _ in range(25):
    p=expit(x@b)
    g=x.T@(w*(p-y))+pen*b
    if abs(g).max()<1.e-10:break
    b-=np.linalg.solve(x.T@((w*p*(1-p))[:,None]*x)+np.diag(pen),g)
 assert abs(g).max()<1.e-8
 return expit(Q@b[1:]+b[0])-.5
def run(m):
 seq,o,c,v,base,ref=history(m)
 rows=[];logs=[];prior=[];cursor=0
 for t,(cut,ids,Q,nmiss) in enumerate(seq[21:]):
    while seq[cursor][0]+19<cut:
        i,k,F,_=seq[cursor];cursor+=1
        y=matured(o,c,v,i,k,cut);ex=np.isfinite(y)&(np.abs(y)>=.03);pos=(y[ex]>0).astype(int)
        counts=np.bincount(pos,minlength=2)
        if counts.min():prior.append((F[ex],pos,.5/counts[pos],i+19))
    X,y,w=[np.concatenate(col) for col in list(zip(*prior))[:3]]
    w=w/w.sum();assert prior[-1][3]<cut and abs(w@y-.5)<1.e-10
    parts=[logit(X[:,k:k+5],y,w,Q[:,k:k+5]) for k in range(0,25,5)]
    joint=logit(X,y,w,Q)
    model=HistGradientBoostingClassifier(max_iter=40,max_depth=2,learning_rate=.05,min_samples_leaf=30,l2_regularization=2,early_stopping=False,random_state=230126)
    boost=model.fit(X,y,sample_weight=w*len(w)).predict_proba(Q)[:,1]-.5
    mix=np.mean(parts,axis=0);score=sgnrank(mix)
    mask=base['keys'][:,1]==t;S,R=base['score'][mask,:2].T
    conf=np.load('priv4/confirm'+m+'.npy')[mask]
    z=np.column_stack([S,R,conf,*parts,joint,boost,mix,(2*S+score)/3,(S+score)/2])
    assert np.isfinite(z).all() and np.array_equal(z[:,:2]>=0,base['calls'][mask,:2]>0)
    rows.append(z);logs.append([m,ref['dates'][t],cut,cut-1,prior[-1][3],cursor,len(prior),len(y),len(ids),nmiss])
 np.savez_compressed(out/(m+'.npz'),scores=np.vstack(rows),labels=labels,keys=base['keys'])
 pd.DataFrame(logs,columns='market date cut last_feature last_train_exit mature_months mixed_months train_extreme n imputed'.split()).to_csv(f'sc/time_{m}.csv',index=False)
 print(m,logs[0],logs[-1],flush=True)
if __name__=='__main__':run(sys.argv[1])
