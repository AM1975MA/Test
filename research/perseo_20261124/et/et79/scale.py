"""ET79B. Same out-of-fold component forecasts, penalize as a fraction of lambda_max."""
from train import *
A=[1.,.5,.1]
names=['panel','top','weak']
def normal(samples):
    x=np.vstack([s.x for s in samples]);y=np.concatenate([s.y for s in samples])
    w=np.concatenate([np.full(len(s.y),1/(len(s.y)*len(samples))) for s in samples])
    m=np.max(abs(x.T@(w*y)))
    models={a:(np.zeros(8) if a==1 or m==0 else Lasso(alpha=m*a,fit_intercept=False,max_iter=30000,tol=1.e-10).fit(x,y,sample_weight=w).coef_) for a in A}
    return m,models
def predict():
    db,_=panel();fits=[];out=[]
    for m in M:
        events=[t for t in db.values() if t.m==m]
        samples=[];fold={}
        for t in events:
            if not t.fit:continue
            q=quarter(t.dt);h=old(events,q)
            if len(h)<6:continue
            x=centered(t.x[t.V])*np.mean([slope(e) for e in h],axis=0)
            samples.append(NS(x=x,y=centered(t.y[t.V]),flag=np.flatnonzero(t.V)<10,end=t.end,q=q))
        for q in sorted(set(s.q for s in samples)):
            prior=[s for s in samples if s.end<q]
            if len(prior)>=4:fold[q]=normal(prior)[1]
        for q in sorted(set(quarter(t.dt) for t in events if t.dt>='2022')):
            train=[s for s in samples if s.end<q]
            m0,coef=normal(train)
            b=np.mean([slope(e) for e in old(events,q)],axis=0)
            for k in names:
                scores=[]
                for a in A:
                    losses=[]
                    for s in train:
                        if s.q not in fold:continue
                        e=(s.x@fold[s.q][a]-s.y)**2
                        if k=='top':
                            if s.flag.sum()<8:continue
                            e=e[s.flag]
                        losses.append(e.mean())
                    scores.append(np.mean(losses))
                pen=.1 if k=='weak' else A[np.argmin(scores)]
                beta=coef[pen]*b
                fits.append(dict(market=m,quarter=q,model=k,max_lambda=m0,ratio=pen,nnz=(beta!=0).sum(),**dict(zip(X,beta))))
                for t in events:
                    if quarter(t.dt)!=q:continue
                    hat=centered(t.x)@beta
                    out.extend(dict(market=m,month=t.mo,model=k,position=i+1,pred=hat[i]) for i in range(10))
    save(fits,'scale_fit');pack(pd.DataFrame(out),'scale_predictions')
def score():
    db,_=panel();out=[]
    for (m,mo,k),g in unpack('scale_predictions').groupby(['market','month','model']):
        t=db[m,mo]
        if not t.fit or t.V[:10].sum()<8:continue
        y=t.y[:10];yr=y-t.y[t.V].mean();hat=g.sort_values('position').pred.to_numpy()
        delta=y[np.argsort(-hat,kind='stable')[:2]].mean()-y[:2].mean() if t.V[:10].all() else np.nan
        out.append(dict(market=m,month=mo,model=k,mse=np.nanmean((hat-yr)**2),delta_orig=delta))
    save(out,'scale_monthly')
    z=pd.DataFrame(out).groupby(['market','model'])[['mse','delta_orig']].mean()
    z['nonzero']=read('scale_fit').assign(used=lambda t:t.nnz>0).groupby(['market','model']).used.sum()
    for r in ['zero','ridge']:
        v=read('reg_summary').query('model==@r').set_index('market').mse
        z['r2_'+r]=[1-row.mse/v.loc[m] for (m,k),row in z.iterrows()]
    print(z.to_string());save(z.reset_index(),'scale_summary')
if __name__=='__main__': {'predict':predict,'score':score}[sys.argv[1]]()
