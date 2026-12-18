from score import *
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score,balanced_accuracy_score
from scipy.stats import wasserstein_distance
v=sample()
p=pd.read_csv(D/'predictions.csv',float_precision='round_trip')
h=pd.read_csv(D/'features.csv',float_precision='round_trip')
y=read('outcome')
s=pd.read_csv(D/'summary.csv').query("period=='main'")
results=[]
for m in markets:
    master=pd.read_csv('et139/'+m+'.csv',float_precision='round_trip')
    f=h[h.market==m].reset_index(drop=True)
    ready=[];prev=None;err=[]
    for i,r in f.iterrows():
        a=master[master.date==r.date]
        x=np.sort(logit(a.P))
        quant=np.array([.1*x[0]+.9*x[1],(x[4]+x[5])/2,.9*x[8]+.1*x[9]])
        assert np.allclose(quant,[r.q10,r.q50,r.q90])
        mean=np.average(logit(a.P),weights=a.q)
        if prev is not None:
            b,M,Q=prev
            dv=mean-M
            assert np.allclose([dv*(np.std(x)-np.std(b)),dv/(np.std(x)+1e-6),np.sign(dv)*wasserstein_distance(b,x)],[r.interaction,r.scaled,r.signed])
            assert np.allclose(quant-Q,[r.lo,r.mid,r.hi])
        prev=x,mean,quant
        g=p[(p.market==m)&(p.date==r.date)].iloc[0]
        mature=[(j,t) for j,t,end in ready if end<r.date]
        ix=[j for j,t in mature];target=np.array([t for j,t in mature])
        assert len(ix)==g.n
        if r.date>='2024':
            for ref,cols in refs.items():
                for label,more in adds.items():
                    keys=cols+more
                    z=f.loc[ix,keys].values
                    def scale(w):return np.clip((w-z.mean(0))/np.where(z.std(0)<1e-10,1,z.std(0)),-3,3)
                    fit=LogisticRegression(C=.25,class_weight='balanced',tol=1e-10,max_iter=400).fit(scale(z),target)
                    score=fit.predict_proba(scale(f.loc[[i],keys].values))[0,1]
                    err.append(abs(score-g[ref+'_'+label]))
        lab=y.loc[a.row];delta=lab.up.sum()-lab.dn.sum()
        if lab.valid.all() and delta:
            ready.append((i,int(delta>0),lab.end.iloc[0]))
            assert v[(v.market==m)&(v.date==r.date)].up.item()==int(delta>0)
    assert max(err)<2e-6
    g=v[(v.market==m)&(v.year>='2024')]
    for row in s[s.market==m].itertuples():
        t=g.up.values;x=g[row.ref+'_'+row.feature].values
        assert np.allclose([balanced_accuracy_score(t,x>=.5),roc_auc_score(t,x),np.mean((x-t)**2)],[row.BA,row.AUC,row.Brier])
    results.append([m,len(err),max(err),len(g)])
print(results)
