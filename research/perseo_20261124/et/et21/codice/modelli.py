from base import *
from sklearn.ensemble import ExtraTreesRegressor
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
import sys
PRIM=['D2v','D3','D4']; SEED=20261213
@lru_cache(None)
def dati(h):
    z=pd.read_csv(O/'esiti.csv.gz',parse_dates=['date','end'],dtype={'h':str},float_precision='round_trip')
    z=z[z.h==h].reset_index(drop=True);assert len(z)==2651
    test=z[z.date>='2022-01-01'].copy()
    cuts=[]
    for q,g in test.groupby(test.date.dt.to_period('Q')):
        cut=q.start_time; t=z[z.valid & (z.end<cut)]
        n=t.groupby('market').date.nunique()
        assert len(n)==3 and n.min()>=12 and t.end.max()<cut<=g.date.min()
        w=1/(3*t.groupby('market').date.transform('nunique')*t.groupby(G).market.transform('size'))
        assert np.allclose(w.groupby(t.market).sum(),1/3)
        f=t.assign(win=t.ret>0).groupby(G).win.mean().groupby('market').mean()
        test.loc[g.index,'Locale']=g.market.map(f)
        test.loc[g.index,'cut']=cut;test.loc[g.index,'latest']=t.end.max()
        cuts.append((t.index.to_numpy(),g.index.to_numpy(),w.to_numpy(),t.ret.to_numpy(),dict(h=h,cut=cut,latest=t.end.max(),n_train=len(t),n_test=len(g),**n.to_dict())))
    return test,cuts
@lru_cache(None)
def mat(key):
    with np.load(O/'segnali.npz') as data:return data[key]
def pred(x,z,y,w,seed):
    reg=ExtraTreesRegressor(n_estimators=64,criterion='squared_error',min_samples_leaf=24,max_depth=5,max_features=.5,bootstrap=False,random_state=seed,n_jobs=1)
    reg.fit(x,y,sample_weight=w)
    a=reg.apply(x);b=reg.apply(z); width=max(a.max(),b.max())+1
    offsets=width*np.arange(64)
    fl=(a+offsets).ravel()
    tot=np.bincount(fl,weights=w.repeat(64),minlength=width*64)
    num=np.bincount(fl,weights=(w*(y>0)).repeat(64),minlength=width*64)
    idx=b+offsets
    return (num[idx]/tot[idx]).mean(axis=1),reg.predict(z)
def run(arg):
    h,name,seed=arg; t,cuts=dati(h)
    X=mat('Q') if name=='Q' else np.column_stack((mat('Q'),mat(name)))
    p=np.full(2651,np.nan);r=p.copy()
    for i,j,w,y,info in cuts:
        p[j],r[j]=pred(X[i],X[j],y,w,seed)
    assert np.isfinite(p[t.index]).all()
    return h,name+('' if seed==SEED else '_'+str(seed)),p[t.index],r[t.index]
def check():
    h,name,p,r=run(('5','Q',SEED))
    df=dati(h)[0][K].assign(prob0=p,pred0=r)
    c=pd.read_csv(D/'Q2.csv',parse_dates=['date'],float_precision='round_trip').merge(df,on=K,validate='1:1')
    pe=abs(c.prob0-c.prob).max();re=abs(c.pred0-c.pred).max()
    print('Q2',len(c),pe,re,flush=True)
    assert len(c)==len(df)==1880 and pe<1e-12 and re<1e-12
    save(pd.DataFrame([dict(n=len(c),max_abs_p=pe,max_abs_ret=re)]),'parita.csv')
def main():
    check()
    with np.load(O/'segnali.npz') as f:names=f.files
    frames={h:dati(h)[0].copy() for h in HS}
    save(pd.DataFrame([info for h in HS for *_,info in dati(h)[1]]),'stime.csv')
    jobs=[(h,key,SEED) for key in ['Q']+PRIM+[k for k in names if k not in PRIM+['Q']] for h in HS]
    jobs+=[(h,key,seed) for seed in [11,37] for key in ['Q']+PRIM for h in HS]
    with ProcessPoolExecutor(max_workers=6) as pool:
        for i,(h,name,p,r) in enumerate(pool.map(run,jobs)):
            frames[h][name]=p;frames[h]['r_'+name]=r
            if (i+1)%4==0:print(i+1,len(jobs),name,flush=True)
            if i==15: save(pd.concat(frames.values()),'prima.csv.gz')
    save(pd.concat(frames.values()),'previsioni.csv.gz')
if __name__=='__main__':main()
