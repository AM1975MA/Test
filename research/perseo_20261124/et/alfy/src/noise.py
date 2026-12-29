"""Diagnostic only. This file never opens actual price data."""
import numpy as np
from scipy.stats import rankdata,ttest_1samp
from sklearn.linear_model import Ridge
from .data import C
from .pipeline import panel,section,outcomes
from .validation import folds

def simulate(seed,T=1008,N=64):
    rng=np.random.default_rng(seed)
    q=100*np.cumprod(1+rng.uniform(-.011,.011,(T*2,N)),axis=0)
    o,c=q[::2],q[1::2]
    h=np.maximum(c,o)*(1+rng.uniform(0,.004,o.shape))
    l=np.minimum(c,o)*(1-rng.uniform(0,.004,o.shape))
    return dict(open=o,high=h,low=l,close=c,volume=rng.integers(10000,50001,o.shape),
                ids=np.arange(N),status=np.full(o.shape,'ACTIVE',dtype='U10'),
                cash_dividend=np.zeros_like(o),split_ratio=np.ones_like(o),
                is_member=np.ones_like(o),is_leveraged_or_inverse=np.zeros_like(o),
                asset_class=np.broadcast_to(np.array(['EQUITY','BOND','OTHER'])[np.arange(N)%3],o.shape))

def fit_predict(rows,fit,test):
    trainX=np.vstack([rows[t][0] for t in fit])
    trainY=np.vstack([rows[t][1][:,1:] for t in fit])
    model=Ridge(alpha=C['alpha'],solver='cholesky').fit(trainX,trainY)
    return {t:model.predict(rows[t][0]) for t in test}

def auditpath(number):
    seed=np.random.SeedSequence(C['seed'],spawn_key=(number,))
    a=panel(simulate(seed,C['days'],C['assets']))
    cache={}
    output=[]
    for h in C['horizons']:
        rows={}
        path=[]
        for fit,test in folds(h,C['days']):
            for t in np.r_[fit,test]:
                if t not in rows:
                    if t not in cache:
                        cache[t]=section(a,t)
                    s=cache[t]
                    rows[t]=(s['X'],outcomes(a,t,h,s),s['momentum'])
            pred=fit_predict(rows,fit,test)
            for t in test:
                _,Y,m=rows[t]
                r=Y[:,0]
                scores=np.column_stack((m,pred[t],r))
                if len(r)<C['top'] or not np.isfinite(scores).all():
                    raise ValueError('incomplete path')
                ranks=rankdata(scores,axis=0)
                z=ranks-ranks.mean(axis=0)
                z/=np.linalg.norm(z,axis=0)
                ic=z.T@z[:,-1]
                pick=np.argsort(scores,axis=0,kind='stable')[-C['top']:]
                path.append([ic,r[pick].mean(axis=0)])
        data=np.asarray(path)
        returns=data[:,1]
        sr=returns.mean(axis=0)/returns.std(axis=0,ddof=1)*np.sqrt(252/h)
        for k,name in enumerate(['mom63','ridge_vol','ridge_resid','oracle']):
            output.append(dict(seed=number,H=h,model=name,n=len(data),
                               IC=data[:,0,k].mean(),Sharpe=sr[k]))
    return output

def family(df):
    from scipy.stats import t as student
    out=[]
    for (h,m),g in df.groupby(['H','model']):
        if sorted(g.seed)!=list(range(C['simulations'])) or not (g.n==(C['days']-2-h-C['first_test'])//h+1).all():
            raise ValueError('missing seeds/dates')
        for metric in ('IC','Sharpe'):
            v=g[metric].to_numpy()
            if not np.isfinite(v).all():
                raise ValueError('nonfinite')
            if m=='oracle' and metric=='IC':
                if v.min()<=.99: raise ValueError('oracle IC')
                continue
            stat,p=ttest_1samp(v,0.)
            if not np.isfinite(stat+p): raise ValueError('degenerate')
            if m=='oracle':
                if stat<=0 or p>=.05: raise ValueError('oracle Sharpe')
                continue
            err=student.ppf(.975,len(v)-1)*v.std(ddof=1)/np.sqrt(len(v))
            out.append(dict(H=int(h),model=m,metric=metric,mean=v.mean(),lo=v.mean()-err,
                            hi=v.mean()+err,t=stat,p=p))
    if len(out)!=12 or len(df)!=8*C['simulations']:
        raise ValueError('incomplete family')
    adj=0.
    for i,r in enumerate(sorted(out,key=lambda a:a['p'])):
        adj=max(adj,min(1.,(len(out)-i)*r['p']))
        r['p_holm']=adj
    return out
