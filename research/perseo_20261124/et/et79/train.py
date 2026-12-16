"""Generate predictions and prior-only decision records. Does not score test outcomes."""
from core79 import *
from sklearn.linear_model import LogisticRegression,Lasso
from sklearn.ensemble import RandomForestClassifier
import sklearn
from functools import lru_cache
def centered(x):return x-x.mean(axis=0)
def packtrain(hist):
    x=np.concatenate([t.x[t.V] for t in hist])
    y=np.concatenate([centered(t.y[t.V]) for t in hist])
    w=np.concatenate([np.full(t.V.sum(),1/(len(hist)*t.V.sum())) for t in hist])
    xc=np.vstack([centered(t.x[t.V]) for t in hist])
    assert abs(w.sum()-1)<1e-12
    return x,xc,y,w
def ridge(arrs):
    a,b,y,w=[np.concatenate(v) for v in zip(*arrs)]
    w=w/len(arrs)
    sd=np.sqrt(w@(a-(w@a))**2);assert sd.min()>0
    z=b/sd
    beta=np.linalg.solve((z.T*w)@z+.1*np.eye(8),(z.T*w)@y)/sd
    return beta,sd
def logfit(x,y,w,intercept):
    assert np.isclose(w.sum(),1)
    return LogisticRegression(C=10.,fit_intercept=intercept,tol=1.e-10,max_iter=600).fit(x,y,sample_weight=w)
def duel(h,only,sd):
    xx=[];yy=[];ww=[]
    for t in h:
        if only:i,j=t.sw.T
        else:
            a,b=np.triu_indices(len(t.u),1);i=t.u[a];j=t.u[b]
        diff=t.y[i]-t.y[j];ok=abs(diff)>1.e-12
        z=(t.x[i[ok]]-t.x[j[ok]])/sd
        assert len(z)>0
        xx.extend([z,-z]);yy.extend([diff[ok]>0,diff[ok]<0])
        ww.append(np.full(2*len(z),1/(2*len(z)*len(h))))
    return logfit(np.vstack(xx),np.concatenate(yy),np.concatenate(ww),False).coef_[0]/sd
def slope(t):
    x=centered(t.x[t.V]);y=centered(t.y[t.V])
    den=(x*x).sum(0)
    return np.divide(x.T@y,den,out=np.zeros(8),where=den>1e-14)
def quarter(dt):return str(pd.Period(dt,freq='Q').start_time.date())
def old(hist,cut):return [e for e in hist if e.fit and e.end<cut]
def combo(h):
    # All training samples are historical, including every validation fold.
    slopes={e.dt:slope(e) for e in h}
    def past(cut):
        return np.mean([slopes[e.dt] for e in h if e.end<cut],axis=0)
    samples=[]
    for e in h:
        cut=quarter(e.dt)
        if len(old(h,cut))<6:continue
        samples.append((cut,e.end,centered(e.x[e.V])*past(cut),centered(e.y[e.V])))
    def coeff(train,alpha):
        x=np.vstack([t[2] for t in train]);y=np.concatenate([t[3] for t in train])
        w=np.concatenate([np.full(len(t[3]),1/len(t[3])) for t in train])
        return Lasso(alpha=alpha,fit_intercept=False,tol=1e-10,max_iter=30000).fit(x,y,sample_weight=w).coef_
    AL=[1e-4,1e-5,1e-6];loss={a:[] for a in AL}
    for cut in sorted(set(s[0] for s in samples)):
        prior=[s for s in samples if s[1]<cut]
        if len(prior)<4:continue
        for a in AL:
            b=coeff(prior,a)
            loss[a].extend([np.mean((x@b-y)**2) for q,_,x,y in samples if q==cut])
    scores=[np.mean(loss[a]) if loss[a] else np.nan for a in AL]
    lam=AL[np.argmin(scores)] if loss[AL[0]] else np.nan
    w=coeff(samples,lam) if np.isfinite(lam) else np.ones(8)/8
    return np.mean(list(slopes.values()),axis=0),w,lam,scores,len(loss[AL[0]])
def train(db,cut,records,emit=True):
    history={m:old([e for e in db.values() if e.m==m],cut) for m in M}
    assert min(len(h) for h in history.values())>=12
    common={m:np.mean([e.y[e.V].mean() for e in h]) for m,h in history.items()}
    blocks={m:packtrain(h) for m,h in history.items()}
    E,sd=ridge(list(blocks.values()))
    models={}
    for m,h in history.items():
        rankhist=[t for t in h if t.ready]
        assert len(rankhist)>=12 and max(e.end for e in h)<cut
        local,dev=ridge([blocks[m]])
        slope8,coef,lam,scores,nfold=combo(h)
        x,xc,y,w=blocks[m]
        labels=np.concatenate([t.y[t.V]>np.median(t.y[t.V]) for t in h])
        lg=logfit(x/dev,labels,w,True)
        rf=RandomForestClassifier(n_estimators=128,max_depth=3,min_samples_leaf=.02,max_features='sqrt',random_state=791216,n_jobs=1).fit(x,labels,sample_weight=w)
        b=dict(ridge=E,local=local,mean=slope8/8,lasso=slope8*coef,all=duel(rankhist,False,dev),swap=duel(rankhist,True,dev))
        level=.5*(common[m]+np.mean(list(common.values())))
        pred=[t for t in db.values() if t.m==m and quarter(t.dt)==cut]
        for t in pred:
            xx=centered(t.x)
            prob=rf.predict_proba(t.x/dev)[:,1]
            predic={k:xx@j for k,j in b.items()}
            assert max(abs(v.mean()) for v in predic.values())<1.e-12
            assert all((v+level>-1).all() for k,v in predic.items() if k not in ['all','swap'])
            models[t.m,t.mo]=dict(**predic,orig=t.x[:,0],forest=prob,logit=lg.predict_proba(t.x/dev)[:,1],
                                    freq=float(w@labels),level=level,home=common[m])
        rec=dict(market=m,cut=cut,n=len(h),nrank=len(rankhist),last=max(e.end for e in h),last_shared=max(e.end for seq in history.values() for e in seq),penalty=lam,cv_n=nfold,intercept=lg.intercept_[0])
        for k,v in {**b,'combine':coef,'logit':lg.coef_[0]/dev,'scale':dev,'rf_importance':rf.feature_importances_,'validation':scores}.items():
            rec.update({k+'_'+str(i):u for i,u in enumerate(v)})
        records.append(rec)
    return models
def actions(db,forecasts):
    rows=[];pol=[];pre=[]
    for m in M:
        store=[]
        for key in sorted(k for k in forecasts if k[0]==m):
            t=db[key];f=forecasts[key];a=t.z.copy();cut=quarter(t.dt)
            hist=[v for end,v in store if end<cut];n=len(hist)
            assert all(y['dt']<cut for y in hist)
            def factor(both):
                num=sum(v['allxy' if both else 'xy'] for v in hist);den=sum(v['allxx' if both else 'xx'] for v in hist)
                return float(np.clip(num/den,0,1)) if n>=12 and den>0 else np.nan
            alpha=factor(False);alpha_all=factor(True)
            loc=np.mean([v['y'] for v in hist]) if n>=12 else np.nan
            vals={}
            for name in ['ridge','local','mean','lasso','orig','forest','logit','all','swap']:
                v=f[name];x=np.r_[0.,v[t.sw[:,0]]-v[t.sw[:,1]]];assert len(x)==len(a)
                vals[name]=x
                p,j=choose(a.assign(score=x),'score')
                pol.append(dict(market=m,date=t.dt,month=t.mo,model=name,pre=p,final=j,options=len(a)-1))
            a=a.assign(**vals)
            a['raw']=a.ridge*a.weight
            a['projected']=False
            target=None
            if len(a)>1:
                b=a.iloc[1:];best=b[b.raw>=b.raw.max()-1.e-12].sort_values(['position','slot','challenger']).iloc[0]
                target=int(best.action)
                a.loc[a.action==target,'projected']=True
                if t.ready:
                    i,j=t.sw.T
                    x=b.ridge.to_numpy();y=t.y[i]-t.y[j]
                    p=list(b.action).index(target)
                    store.append((t.end,dict(dt=t.dt,xy=x[p]*y[p],xx=x[p]**2,allxy=(x*y).mean(),allxx=(x*x).mean(),y=y[p])))
            a['selected']=alpha*a.raw;a['pooled']=alpha_all*a.raw;a['half']=.5*a.raw;a['historical']=loc*a.weight
            a['alpha']=alpha;a['alpha_all']=alpha_all;a['n_fit']=n;a['cut']=cut
            a['latest_sel']=max((end for end,_ in store if end<cut),default='')
            rows.append(a.drop(columns=['r01_gross','e01_gross','r01','e01','cost_only','plan'],errors='ignore'))
    return pd.concat(rows,ignore_index=True),pd.DataFrame(pol)
def main():
    db,meta=panel();fits=[];out={};frames=[]
    cuts=sorted({quarter(e.dt) for e in db.values() if e.dt>='2022'})
    for cut in cuts:
        fs=train(db,cut,fits)
        for key,f in fs.items():
            t=db[key];g=t.g[ID+['position']].copy()
            g=g.assign(**f);frames.append(g)
        out.update(fs)
        print(cut,len(fs),flush=True)
    pack(pd.concat(frames,ignore_index=True),'pred')
    save(fits,'fit')
    a,pol=actions(db,out)
    pack(a,'actions');save(pol,'picks')
    print('locked',len(out),len(a))
if __name__=='__main__':main()
