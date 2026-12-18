from common154 import *
from scipy.optimize import brentq
from scipy.special import softmax
from sklearn.metrics import roc_auc_score,mean_absolute_error
def diagnostics():
    a=rd(Z/'decisions.csv');f=rd(Z/'panel.csv.gz');rows=[]
    assert (f.prior<f.date).all() and (f['last']<f.date).all()
    assert a.valid.sum()==a.train.notna().sum() and (a.loc[a.valid,'last']<a.loc[a.valid,'date']).all()
    for m in M:
        u=rd(Z/'universe.csv').query('m==@m').dropna(subset=['ret'])
        g=f[f.m==m]
        for date,h in g.groupby('date'):
            assert (u.end<date).sum()==h.n.iloc[0]
        for date,h in a[(a.m==m)&a.valid].groupby('date'):
            old=decisions(m).merge(g,on=['m','date','ticker','end'])
            assert (old.end<date).sum()==h.train.iloc[0]
        for name,x in [('all',g[g.date>='2024']),('UNICA',g.merge(a[a.m==m][['date','ticker']],on=['date','ticker']))]:
            v=x.dropna(subset=['ret']);y=v.ret.values
            label=np.select([y<=-.08,y<0,y<.08],[0,1,2],default=3)
            z=v[['bigloss','smallloss','smallwin','bigwin']].values
            assert np.allclose(z.sum(1),1)
            w=y>=.08;mask=v.protected.values
            def auc(y,s):return roc_auc_score(y,s) if np.unique(y).size>1 else np.nan
            rows.append([m,name,len(x),len(v),*np.bincount(label,minlength=4),(z.argmax(1)==label).mean(),auc(w,v.winner),mask.sum(),(mask&w).sum(),auc(y>=0,v.prob),abs(y-v.expected).mean(),abs(y-v.avg).mean(),y.mean(),v.expected.mean(),(y[y>=0]).mean(),v.gain[y>=0].mean(),(-y[y<0]).mean(),v.loss[y<0].mean()])
    x=pd.DataFrame(rows,columns='m scope predictions n bigloss loss gain winner accuracy winner_auc protected caught sign_auc mae base_mae mean_ret mean_pred gain_true gain_est loss_true loss_est'.split())
    save(x,'metrics');print(x.round(3).to_string(index=False),flush=True)
def compare():
    x=rd(Z/'decisions.csv');rows=[];details=[];weights=[]
    for m in M:
        nav=rd(Z/('nav_'+m+'.csv')).set_index('date');nav.index=pd.to_datetime(nav.index)
        tab=rd(Z/('paths_'+m+'.csv'));assert len(tab)==259 and tab.err.max()<1e-7
        ref=rd('et152/accounts.csv').query("m==@m and rule=='UNICA'").iloc[0]
        b=tab.iloc[0]
        assert abs(b.cagr-ref.cagr)<1e-8 and abs(b.dd-ref.dd)<1e-8
        vals='n half target invested cagr dd missed saved net harm big orders fees stops'.split()
        rows.append([m,'UNICA','native',*b[vals]])
        for rule in ['guard','free']:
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
if __name__=='__main__':diagnostics();compare()
