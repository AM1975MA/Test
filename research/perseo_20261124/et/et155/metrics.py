from base import *
from scipy.optimize import brentq
from scipy.special import softmax
from sklearn.metrics import roc_auc_score,mean_absolute_error
def compare():
    x=rd(Z/'decisions.csv');rows=[];details=[];weights=[]
    for m in M:
        nav=rd(Z/('nav_'+m+'.csv')).set_index('date');nav.index=pd.to_datetime(nav.index)
        tab=rd(Z/('paths_'+m+'.csv'));assert len(tab)==388 and tab.err.max()<1e-7
        ref=rd('et152/accounts.csv').query("m==@m and rule=='UNICA'").iloc[0]
        b=tab.iloc[0]
        assert abs(b.cagr-ref.cagr)<1e-8 and abs(b.dd-ref.dd)<1e-8
        vals='n half target invested cagr dd missed saved net harm big orders fees stops'.split()
        rows.append([m,'UNICA','native',*b[vals]])
        for rule in rules:
            sub=tab[tab.rule==rule];r=sub.iloc[0];u=sub.iloc[1:]
            assert sub.target.max()-sub.target.min()<1e-10 and sub.n.nunique()==1 and sub.half.nunique()==1
            rows.append([m,rule,'model',*r[vals]])
            rows.append([m,rule,'random',*u[vals].mean()])
            delta=u.invested.to_numpy()-r.invested;w=np.ones(len(u))/len(u)
            if delta.min()<-1e-10 and delta.max()>1e-10:
                z=delta/delta.std();k=brentq(lambda v:softmax(z*v)@z,-1000,1000);w=softmax(z*k)
            elif np.min(abs(delta))<1e-10:
                w=(abs(delta)<1e-10).astype(float);w/=sum(w)
            else:raise ValueError((m,rule,delta.min(),delta.max()))
            assert abs(w@delta)<1e-9
            weights.extend([[m,rule,i+1,p] for i,p in enumerate(w)])
            rows.append([m,rule,'balanced',*(w@u[vals].values)])
            ratio=r.invested/b.invested
            scaled=stats((1+ratio*nav.UNICA.pct_change().fillna(0)).cumprod(),'2024')
            details.append([m,rule,u.cagr.nunique(),1/(w@w),w.max(),(u.cagr>r.cagr+1e-8).sum(),(u.missed<r.missed-1e-8).sum(),scaled['cagr'],scaled['dd'],*u.cagr.quantile([.05,.5,.95])])
    a=pd.DataFrame(rows,columns=['m','rule','sample']+vals);save(a,'results')
    print(a[['m','rule','sample','invested','cagr','dd','missed','saved','harm','big']].round(4).to_string(index=False))
    save(pd.DataFrame(weights,columns='m rule path w'.split()),'balance')
    save(pd.DataFrame(details,columns='m rule distinct effective max_weight higher_cagr lower_missed scaled_cagr scaled_dd p05 median p95'.split()),'sensitivity')
if __name__=='__main__':compare()
