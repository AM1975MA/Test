from base import *
from sklearn.ensemble import HistGradientBoostingRegressor
def fit155(m,g):
    weights=decisions(m).groupby('date').weight.sum()
    g=g.copy();g['total']=g.date.map(weights)
    assert g.total.min()>0 and g.total.notna().all()
    rows=[]
    for date,z in g.groupby('date'):
        if date<'2024':continue
        h=g[(g.end<date)&g.ret.notna()]
        assert h.date.nunique()>=4 and (z.prior<date).all()
        x,b=scale(h[cols],z[cols]);y=h.ret.values
        w=z[['m','date','ticker','end','ret','prior']].copy()
        w['last']=h.end.max();w['n']=len(h)
        cost=np.abs(y)*h.total.values
        for key,wt in [('plain',None),('risk',cost/cost.mean())]:
            w[key]=LogisticRegression(C=.1,max_iter=400,tol=1e-7).fit(x,y<0,sample_weight=wt).predict_proba(b)[:,1]
        for q in (10,50,90):
            w['h'+str(q)]=np.quantile(y,q/100)
            w['q'+str(q)]=HistGradientBoostingRegressor(loss='quantile',quantile=q/100,max_iter=35,learning_rate=.07,max_leaf_nodes=7,min_samples_leaf=30,l2_regularization=1,early_stopping=False,random_state=155).fit(x,y).predict(b)
        w['cross']=(w.q10>w.q50)|(w.q50>w.q90)
        w[['q10','q50','q90']]=np.sort(w[['q10','q50','q90']].values,axis=1)
        rows.append(w)
    return pd.concat(rows)
if __name__=='__main__':
    f=build()
    assert len(f.merge(rd('et154/universe.csv'),on=['m','date','ticker','end'],validate='1:1'))==58030
    rows=[]
    for m in M:
        rows.append(fit155(m,f[f.m==m]));print(m,len(rows[-1]),flush=True)
    x=pd.concat(rows)
    assert len(x)==37519 and (x['last']<x.date).all()
    x.to_csv(Z/'panel.csv.gz',index=False,compression={'method':'gzip','mtime':0},float_format='%.15g')
