"""AD04. Expanding fits from closed, embargoed months and one live input per market."""
from base04 import *
from scipy.special import expit
def fit(h,u,names):
    center=h[names].mean()
    scale=h[names].std(ddof=0).replace(0,1)
    def design(a):
        v=((a[names]-center)/scale).fillna(0.).clip(-3,3).to_numpy()
        return np.column_stack([v,*(a.market.eq(m) for m in M)])
    X=design(h);U=design(u)
    y=h.event.to_numpy();n=len(y)
    q=np.diag(np.r_[np.ones(len(names)),np.zeros(3)])
    # One prior failure and one prior success per market at its intercept.
    d=np.vstack([X,np.tile(np.eye(X.shape[1])[-3:],(2,1))])
    obs=np.r_[y,np.ones(3),np.zeros(3)]
    penalty=.25*n*q
    b=np.zeros(X.shape[1])
    for _ in range(25):
        p=expit(d@b);g=d.T@(p-obs)+penalty@b
        if abs(g).max()<1.e-10:break
        b-=np.linalg.solve(d.T@((p*(1-p))[:,None]*d)+penalty,g)
    assert abs(g).max()<1.e-9
    B=np.linalg.solve(X.T@X+n*q,X.T@h[['depth','excess']].to_numpy())
    co=pd.DataFrame(dict(feature=names+M,center=np.r_[center,np.zeros(3)],scale=np.r_[scale,np.ones(3)],
            logit=b,depth=B[:,0],excess=B[:,1]))
    return np.column_stack([expit(U@b),np.clip(U@B,0.,1.)]),co
def train(h,u):
    mo=u.month.iloc[0];assert list(u.market)==M
    assert h.end.max()<mo+'-01' and h.month.max()<str(pd.Period(mo)-1)
    assert h.groupby('market').size().nunique()==1 and h.groupby('month').size().eq(3).all()
    assert len(h)>=36 and u.cutoff.lt(u.date).all() and u.known.lt(u.date).all()
    r=u[['market','month','date','cutoff','fav','other']].reset_index(drop=True).copy()
    r['train_months']=len(h)//3;r['last_train']=h.month.max();r['last_maturity']=h.end.max()
    r['imputed']=u[FEATURES].isna().sum(1).to_numpy()
    a=h.groupby('market').agg(wins=('event','sum'),n=('event','size'),D=('depth','mean'),E=('excess','mean')).loc[M]
    r['Freq_p']=((a.wins+1)/(a.n+2)).values
    r['Freq_d']=a.D.values;r['Freq_e']=a.E.values
    coefs=[]
    for model,names in [('Vol',['lnvol']),('Risk',FEATURES)]:
        pred,co=fit(h,u,names)
        for i,k in enumerate(['p','d','e']):r[model+'_'+k]=pred[:,i]
        co['model']=model;co['month']=mo;coefs.append(co)
    for name in ['Freq','Vol','Risk']:
        r[name]=(r[name+'_p']>=1/3)&u.lnvol.notna().to_numpy()
    return r,pd.concat(coefs,ignore_index=True)
def asof(x,y,i):
    current=x[x.month==MONTH[i]].set_index('market').loc[M].reset_index()
    past=y[y.month<MONTH[i-1]].copy()
    past=past[past.groupby('month').end.transform('max')<MONTH[i]+'-01']
    h=past.merge(x[x.month<MONTH[i-1]],on=['market','month','date'],validate='one_to_one')
    assert len(h)==len(past)
    return train(h,current)
def main():
    x=get('signals');y=labels();forecasts=[];weights=[]
    for i in range(24,82):
        a,b=asof(x,y,i);forecasts.append(a);weights.append(b)
        xx=x[x.month<=MONTH[i]].copy()
        yy=y[y.month<MONTH[i-1]].copy()
        c,d=asof(xx,yy,i)
        pd.testing.assert_frame_equal(c,a,check_exact=True)
        pd.testing.assert_frame_equal(d,b,check_exact=True)
        xx=x.copy();yy=y.copy()
        xx.loc[xx.month>MONTH[i],FEATURES]=1e8
        yy.loc[yy.month>=MONTH[i-1],['depth','excess','event']]=-1e8
        c,d=asof(xx,yy,i)
        pd.testing.assert_frame_equal(c,a,check_exact=True)
        pd.testing.assert_frame_equal(d,b,check_exact=True)
    f=pd.concat(forecasts)
    assert len(f)==174 and f.notna().all().all()
    save(f,'forecasts');save(pd.concat(weights),'coefficients')
    print('58 monthly prefixes and future perturbations matched. Forecasts saved',len(f),flush=True)
if __name__=='__main__':main()
