from score import *
from scipy.stats import wasserstein_distance,skew
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import balanced_accuracy_score,roc_auc_score
h=pd.read_csv(D/'features.csv',float_precision='round_trip')
p=pd.read_csv(D/'predictions.csv',float_precision='round_trip')
f=read('forecast');y=read('outcome')
rows=[];log=[]
extra=['location','shape','turnover']
for m in markets:
    dates,tick,c=bars(m)
    a=h[h.market==m].copy().reset_index(drop=True)
    master=pd.read_csv('et139/'+m+'.csv',float_precision='round_trip')
    last=None;prev=set();ready=[]
    for i,r in a.iterrows():
        g=master[master.date==r.date]
        z=logit(g.P.values);ids=set(f.loc[g.row,'ticker'])
        assert np.isclose(skew(z),r['skew'])
        assert np.isclose(wasserstein_distance(last,z) if i else 0,r.w1)
        a.loc[i,extra]=[abs(z.mean()-last.mean()),wasserstein_distance(z-z.mean(),last-last.mean()),1-len(ids&prev)/10] if i else [0]*3
        last=z;prev=ids
        k=dates.searchsorted(pd.Timestamp(r.date))
        q=c[k-64:k,tick.get_indexer(list(ids))]
        q=np.where(q>0,q,np.nan)
        ret=q[1:]/q[:-1]-1
        rv=[]
        for j in range(10):
            for l in range(j):
                v=ret[:,[j,l]];v=v[np.isfinite(v).all(1)]
                if len(v)>=42:rv.append(np.corrcoef(v.T)[0,1])
        assert len(rv)==r.pairs and np.isclose(np.mean(rv),r.rho)
        old=[w for w in ready if w[0]<r.date]
        ix=[w[1] for w in old];t=np.array([w[2] for w in old])
        pr=p[(p.market==m)&(p.date==r.date)].iloc[0]
        record={'market':m,'date':r.date,**a.loc[i,extra].to_dict()}
        for ref in ['H','B']:
            for n in names+extra:
                if n in refs[ref]:continue
                cols=refs[ref]+[n];x=a.loc[ix,cols].values;v=a.loc[[i],cols].values
                if n in extra:
                    record[ref+'_'+n]=model(x,t,v)[0]
                elif len(set(t))>1:
                    def scale(w):return np.clip((w-x.mean(0))/np.where(x.std(0)<1e-10,1,x.std(0)),-3,3)
                    fit=LogisticRegression(C=.25,class_weight='balanced',tol=1e-10,max_iter=400).fit(scale(x),t)
                    assert abs(fit.predict_proba(scale(v))[0,1]-pr[ref+'_'+n])<2e-6
        v=y.loc[g.row];s=int(v.up.sum())-int(v.dn.sum())
        if v.valid.all() and s:ready.append((v.end.iloc[0],i,int(s>0)))
        log.append(record)
ex=pd.DataFrame(log)
ex.to_csv(D/'extra_lock.csv',index=False)
u=sample().merge(ex,on=['market','date'],validate='1:1')
summary=pd.read_csv(D/'summary.csv').query("period=='main'")
for m,g in u[u.year>='2024'].groupby('market'):
    t=g.up.values
    for ref in ['H','B']:
        for n in names+extra:
            if n in refs[ref]:continue
            val=g[ref+'_'+n].values
            ba=balanced_accuracy_score(t,val>=.5)
            auc=roc_auc_score(t,val)
            if n in names:
                q=summary[(summary.market==m)&(summary.ref==ref)&(summary.feature==n)].iloc[0]
                assert np.allclose([ba,auc],[q.BA,q.AUC])
            else:rows.append([m,ref,n,ba,ba-balanced_accuracy_score(t,g[ref]>=.5),auc,((t-val)**2).mean()])
res=pd.DataFrame(rows,columns='market ref indicator BA gain AUC Brier'.split())
res.to_csv(D/'extra.csv',index=False)
print(res.round(4))
