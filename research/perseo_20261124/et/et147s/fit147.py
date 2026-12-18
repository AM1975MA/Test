import sys,hashlib,warnings
sys.path.insert(0,'et146')
from models import features,geom,np,pd,ProcessPoolExecutor
from sklearn.linear_model import LogisticRegression,Ridge
from sklearn.ensemble import RandomForestClassifier,RandomForestRegressor,ExtraTreesClassifier,ExtraTreesRegressor,HistGradientBoostingClassifier,HistGradientBoostingRegressor
import lightgbm as lgb
warnings.filterwarnings('ignore',message='X does not have valid feature names')
cols=features+geom+['q','lv','rr']
models=['linear','forest','extra','hist','lgb']
def data():
    a=pd.read_pickle('et146/cache.pkl')
    a['rr']=a.rankR/a.groupby(['market','date']).row.transform('size')
    assert len(a)==58030 and not a.duplicated(['market','date','family_id']).any()
    return a
def fit(key):
    m,d=key
    a=F[F.market==m];h=a[a.valid&(a.end<d)&(a.date<d)].sort_values(['date','row']);v=a[a.date==d]
    n=len(h);cnt=h.groupby('date').size().values
    w=10/h.groupby('date').row.transform('size').values
    x=h[cols].values.astype(float);z=v[cols].values.astype(float)
    mu=np.nansum(x*w[:,None],axis=0)/np.maximum(1e-10,w@np.isfinite(x))
    x=np.where(np.isfinite(x),x,mu);z=np.where(np.isfinite(z),z,mu)
    sd=np.sqrt(np.average((x-mu)**2,axis=0,weights=w));sd[sd<1e-9]=1
    x=np.clip((x-mu)/sd,-4,4);z=np.clip((z-mu)/sd,-4,4)
    assert h.end.max()<d and len(cnt)>=20 and np.isfinite(x).all()
    y=1+h.up.astype(int).values-h.dn.astype(int).values
    t=h[['gain','pct']].values
    out=v[['row','market','date','rankR']].copy()
    opts=dict(n_estimators=32,max_depth=6,min_samples_leaf=20,max_features=.65,n_jobs=1,random_state=147)
    hist=dict(max_iter=32,max_leaf_nodes=7,min_samples_leaf=30,l2_regularization=2,learning_rate=.07,early_stopping=False,random_state=147)
    lg=dict(n_estimators=32,num_leaves=7,min_child_samples=30,reg_lambda=2,learning_rate=.07,n_jobs=1,random_state=147,verbosity=-1,deterministic=True,force_col_wise=True)
    preds=[]
    for name,C,R in [('linear',LogisticRegression(C=.25,max_iter=1500,tol=1e-9),lambda:Ridge(alpha=4)),('forest',RandomForestClassifier(**opts),lambda:RandomForestRegressor(**opts)),('extra',ExtraTreesClassifier(**opts),lambda:ExtraTreesRegressor(**opts)),('hist',HistGradientBoostingClassifier(**hist),lambda:HistGradientBoostingRegressor(**hist)),('lgb',lgb.LGBMClassifier(**lg),lambda:lgb.LGBMRegressor(**lg))]:
        weight=w if name=='linear' else w/w.mean()
        prob=C.fit(x,y,sample_weight=weight).predict_proba(z)
        assert np.array_equal(C.classes_,[0,1,2])
        r,p=[R().fit(x,u,sample_weight=weight).predict(z) for u in t.T]
        preds.append(np.column_stack([prob,r,np.clip(p,0,1)]))
    for name,b in zip(models+['avg'],preds+[np.mean(preds,axis=0)]):
        for k,g in zip(['dn','mid','up','ret','pct'],b.T):out[name+'_'+k]=g
    rank=lgb.LGBMRanker(objective='lambdarank',**lg)
    out['ltr']=rank.fit(x,(10*t[:,1]).astype(int),group=cnt,sample_weight=w/w.mean()).predict(z)
    assert not out.isna().any().any()
    return out,[m,d,len(v),len(h),len(cnt),h.end.max(),*np.bincount(y),hashlib.sha256(out.to_csv(index=False).encode()).hexdigest()]
if __name__=='__main__':
    import multiprocessing as mp
    F=data()
    keys=list(F[F.date>='2024'].groupby(['market','date']).groups)
    keys.sort(key=lambda t:(t[0]!='TR',t[1],t[0]))
    with ProcessPoolExecutor(5,mp_context=mp.get_context('fork')) as pool:
        out=[]
        for i,b in enumerate(pool.map(fit,keys)):
            out.append(b)
            if i%10==0:print(i+1,flush=True)
    pd.DataFrame([b for a,b in out],columns='m date N train months last_end dn mid up sha256'.split()).to_csv('et147s/lock.csv',index=False)
    pd.concat([a for a,b in out]).to_csv('et147s/pred.csv.gz',index=False,compression={'method':'gzip','mtime':0})
