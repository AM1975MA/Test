"""Common scoring path. No access to test labels, portfolio choices or cutoffs."""
from scipy.stats import rankdata
from sklearn.linear_model import Ridge
from lightgbm import LGBMRegressor
import numpy as np
from src.data import C
from src.validation import folds

names=['mom63','ridge_vol','lgb_vol','mix_vol','ridge_resid','lgb_resid','mix_resid']
def learn(x,y,z):
    ridge=Ridge(alpha=1000.,solver='cholesky').fit(x,y)
    tree=LGBMRegressor(objective='huber',n_estimators=40,num_leaves=7,max_depth=3,
        min_child_samples=100,colsample_bytree=.7,learning_rate=.04,reg_lambda=10.,
        n_jobs=1,random_state=42,deterministic=True,force_col_wise=True,verbosity=-1)
    tree.fit(x,y)
    return np.column_stack((ridge.predict(z),tree.booster_.predict(z,num_threads=1)))
def score(rows,fit,test):
    trainX=np.vstack([rows[t][0] for t in fit])
    trainY=np.vstack([rows[t][1][:,1:] for t in fit])
    z=np.vstack([rows[t][0] for t in test])
    if not np.isfinite(trainX).all() or not np.isfinite(z).all():raise ValueError('input')
    pred=[]
    for y in trainY.T:
        good=np.isfinite(y)
        if not good.any():raise ValueError('no target')
        pred.append(learn(trainX[good],y[good],z))
    res={}
    k=0
    for t in test:
        n=len(rows[t][0])
        col=[rows[t][2]]
        for a in pred:
            pair=a[k:k+n]
            col.extend([pair,rankdata(pair,axis=0).mean(axis=1)/n])
        res[t]=np.column_stack(col)
        k+=n
    return res
def icmat(score,r):
    a=rankdata(np.column_stack((score,r)),axis=0)
    z=a-a.mean(axis=0)
    norm=np.linalg.norm(z,axis=0)
    if norm[-1]==0:raise ValueError('constant outcome')
    # A flat forecast has no ranking power. Keep the date, record a zero.
    z/=np.where(norm==0,1,norm)
    return z[:,:-1].T@z[:,-1]
def holm(p,m=None):
    v=np.asarray(p)
    order=v.argsort()
    out=np.ones(len(p))
    out[order]=np.minimum(1,np.maximum.accumulate(v[order]*((m or len(v))-np.arange(len(v)))))
    return out
