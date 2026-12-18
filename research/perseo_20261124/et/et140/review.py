from score import *
from sklearn.metrics import roc_auc_score,balanced_accuracy_score
from sklearn.linear_model import LogisticRegression
h=pd.read_csv(D/'features.csv',float_precision='round_trip')
s=pd.read_csv(D/'summary.csv')
y=read('outcome')
rng=np.random.default_rng(14001)
r=pd.read_csv(D/'random.csv')
for m in markets:
    a=pd.read_csv(D/(m+'.csv'),float_precision='round_trip')
    b=get(m);g=b[b.date>='2024']
    for k in groups:
        x,t=subset(g,k)
        v=s[(s.market==m)&(s.period=='main')&(s.method==k)].iloc[0]
        assert np.isclose(roc_auc_score(t,x),v.AUC)
        assert np.isclose(.5*(balanced_accuracy_score(t,x>=.5)+balanced_accuracy_score(t,x>.5)),v.BA)
    for d,w in a.groupby('date'):
        assert set(w[w.keep].row)==set(w.iloc[np.argsort(-abs(w.J.values-.5),kind='stable')[:5]].row)
    assert np.array_equal(a.row.values,pd.read_csv('et139/'+m+'.csv').sort_values(['date','R'],ascending=[True,False]).row.values)
    df=h[h.market==m]
    assert (df['last'].fillna('')<df.date).all()
    # Independent solver, date filter and training arrays for A and B.
    prev=[]
    for d,w in a.groupby('date'):
        ready=[v for v in prev if v[0]<d]
        z=df[df.date==d].iloc[0]
        assert z.past==len(ready)
        X=z.values[-9:].astype(float)
        for k in ['A','B']:
            if k=='A':
                x=np.array([p for v in ready for p in v[2]]).reshape(-1,1)
                t=np.array([p for v in ready for p in v[3]])
                test=logit(w.P.values[:,None])
            else:
                x=np.array([v[1] for v in ready if v[4]!=0]);t=np.array([v[4]>0 for v in ready if v[4]!=0]);test=X[None,:]
            if len(set(t))<2:continue
            def norm(v):return np.clip((v-x.mean(0))/np.where(x.std(0)<1e-10,1,x.std(0)),-3,3)
            fit=LogisticRegression(C=.25,class_weight='balanced',tol=1e-10,max_iter=500).fit(norm(x),t)
            assert np.allclose(fit.predict_proba(norm(test))[:,1],w[k].values,rtol=0,atol=2e-6)
        v=y.loc[w.row]
        if v.valid.all():
            mask=(v.up|v.dn).values
            prev.append((v.end.iloc[0],X,logit(w.P.values[mask]),v.up.values[mask],v.up.sum()-v.dn.sum()))
print('OK')
