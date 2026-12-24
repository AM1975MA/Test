from data7 import *
import sys,time
from sklearn.ensemble import RandomForestClassifier
from xgboost import XGBClassifier
from catboost import CatBoostClassifier
def ridge(x,y,w,b,alpha):
    X=np.column_stack([np.ones(len(x)),x]);theta=np.zeros(X.shape[1])
    pen=np.r_[0,np.full(x.shape[1],alpha)]
    for _ in range(60):
        p=expit(X@theta)
        grad=X.T@(w*(p-y))+pen*theta
        if abs(grad).max()<1e-10:break
        theta-=np.linalg.solve((X.T*(w*p*(1-p)))@X+np.diag(pen),grad)
    assert abs(grad).max()<1e-8
    return expit(b@theta[1:]+theta[0])
def run(m):
    q=Walk(m);N=len(q.j)
    pred=np.full((N,13),np.nan);log=[]
    for j in range(10,55):
        tr,te,x,b,y,w=q.advance(j)
        if not len(te):continue
        assert min(y.sum(),len(y)-y.sum())>=1
        W=w*len(w);out=[];names=[];t=np.vstack([b,x])
        for a in [.01,.1,1.]:
            names.append('Ridge_'+str(a));out.append(ridge(x,y,w,t,a))
        for d in [2,4]:
            model=RandomForestClassifier(n_estimators=100,max_depth=d,min_samples_leaf=.02,random_state=147,n_jobs=1,max_features='sqrt')
            model.fit(x,y,sample_weight=W)
            names.append('RF_'+str(d));out.append(model.predict_proba(t)[:,1])
        for k in ['XGB','Cat']:
            for d in [2,4]:
                if k=='XGB':
                    model=XGBClassifier(n_estimators=60,max_depth=d,learning_rate=.05,reg_lambda=5,n_jobs=1,random_state=147,tree_method='hist',eval_metric='logloss',objective='binary:logistic')
                else:
                    model=CatBoostClassifier(iterations=60,depth=d,learning_rate=.05,l2_leaf_reg=5,loss_function='Logloss',thread_count=1,allow_writing_files=False,verbose=False,random_seed=147)
                model.fit(x,y,sample_weight=W)
                for n in [20,60]:
                    names.append(k+'_'+str(d)+'_'+str(n))
                    if k=='Cat':out.append(model.predict_proba(t,ntree_end=n,thread_count=1)[:,1])
                    else:out.append(model.predict_proba(t,iteration_range=(0,n))[:,1])
        Z=np.column_stack(out);pred[te]=Z[:len(te)]
        log.append(dict(j=j,**dict(zip(names,w@((Z[len(te):]-y[:,None])**2)))))
    assert np.isfinite(pred[q.j>=10]).all()
    np.savez_compressed('priv7/classic_'+m+'.npz',pred=pred,names=names)
    save(log,'p7/train_'+m)
if __name__=='__main__':
    check('input','data')
    t=time.time();run(sys.argv[1]);print(sys.argv[1],round(time.time()-t,1),flush=True)
