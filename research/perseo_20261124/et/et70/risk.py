"""ET71. Estimate at each origin from completed history, leave one month out."""
from base70 import *
from scipy.special import expit
from scipy.optimize import minimize
COLS=['RECENTE','mismatch','novelty','fragile']
SPECS={'PIANO':COLS,'TEMPO':COLS[:1],'SENZA_ROSA':[COLS[i] for i in [0,2,3]]}
def fit(data,features,y,cols):
    v=data[cols].values;mu=v.mean(0);sd=v.std(0)
    def score(arr):
        return np.clip(np.divide(arr-mu,sd,out=np.zeros_like(arr,dtype=float),where=sd>1.e-12),-3,3)
    x=score(v);z=score(features[cols].values)
    X=np.column_stack([np.ones(len(y)+2),np.vstack([x,np.zeros((2,len(cols)))])])
    Y=np.r_[y,1,0];L=np.diag([0]+[10]*len(cols))
    b=np.zeros(X.shape[1])
    for step in range(60):
        prob=expit(X@b)
        g=X.T@(prob-Y)+L@b
        if abs(g).max()<2e-12:break
        b-=np.linalg.solve(X.T@((prob*(1-prob))[:,None]*X)+L,g)
    else: raise ArithmeticError('Newton failure')
    eta=np.r_[1,z[0]]
    def loss(w):
        a=X@w
        return np.logaddexp(0,a).sum()-Y@a+5*np.sum(w[1:]**2),X.T@(expit(a)-Y)+L@w
    ref=minimize(loss,np.zeros_like(b),jac=True,method='BFGS',tol=1e-10)
    p=expit(eta@b);err=abs(expit(eta@ref.x)-p)
    assert err<1e-7
    return p,err,dict(beta0=b[0],**{'beta_'+k:t for k,t in zip(cols,b[1:])},
              **{'mu_'+k:t for k,t in zip(cols,mu)},**{'sd_'+k:t for k,t in zip(cols,sd)})
def rate(a):
    return (a.sum()+1)/(len(a)+2)
def run():
    f=get('signals');a=get('labels')
    d=old.get('decisions').set_index(['market','mi'])
    forecasts=[];log=[]
    for m in M:
        s=f[f.market==m].sort_values('mi').reset_index(drop=True)
        l=a[a.market==m].sort_values('mi').reset_index(drop=True)
        assert s[K].equals(l[K]) and len(l)==82 and (s.known<s.date).all() and (s.cutoff<s.date).all()
        s['RECENTE']=np.nan
        for i in range(len(s)):
            r=s.iloc[i]
            prior=l.iloc[:max(i-1,0)]
            train=prior[prior.end<r.month+'-01']
            y=train.reset.to_numpy();h=s.loc[train.index]
            s.loc[i,'RECENTE']=rate(y[-12:])
            if i<24:continue
            assert len(train)==i-1 and h[COLS].notna().all().all()
            here=s.iloc[[i]]
            decision=d.loc[m,i]
            assert (r.month,r.date,r.A,r.B)==(decision.month,decision.date,decision.A,decision.B)
            positive=train[train.reset==1]
            severity=positive.lost.mean() if len(positive) else .5
            out=dict(market=m,mi=i,month=r.month,date=r.date,known=r.known,n=len(y),n_events=y.sum(),
                last=train.month.iloc[-1],last_end=train.end.iloc[-1],STORIA=rate(y),RECENTE=rate(y[-12:]),
                GREZZA=y.mean(),MAI=0.,lost_mean=train.lost.mean(),severity=severity,NETTO=bool(decision.NETTO))
            for model,cols in SPECS.items():
                if np.unique(y).size==1:
                    p,e,w=rate(y),0.,{}
                else:p,e,w=fit(h,here,y,cols)
                log.append(dict(market=m,month=r.month,model=model,prob=p,err=e,intercept_only=not w,**w))
                out[model]=p
            out['alarm']=out['PIANO']>out['STORIA']+1e-10 and len(positive)>0
            out['FILTRO']=out['NETTO'] and not out['alarm']
            out['BREVE']=out['NETTO'] and not (out['RECENTE']>out['STORIA']+1e-10 and len(positive)>0)
            for k in ['STORIA','RECENTE','GREZZA','MAI',*SPECS]:out['lost_'+k]=out[k]*severity
            forecasts.append(out)
    save(forecasts,'forecast');save(log,'fits')
    print('Forecasts',len(forecasts),'max probability difference',get('fits').err.max())
    print(get('forecast').groupby('market')[['NETTO','FILTRO','BREVE','alarm']].sum())
if __name__=='__main__':run()
