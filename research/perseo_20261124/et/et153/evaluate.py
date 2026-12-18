from core import *
from sklearn.metrics import roc_auc_score
from scipy.optimize import brentq
def diagnostic():
    hist=rd(Z/'history.csv');p=rd(Z/'pred.csv')
    s=hist.loc[p.idx].reset_index(drop=True)
    assert (s.date==p.date).all() and (s.ticker==p.ticker).all() and (p['last']<p.date).all()
    scores=[]
    for (m,h),f in p[(p.date>='2024')&s.plan].groupby(['m','horizon']):
        a=s.loc[f.index]
        y=a.loss if h=='economic' else a['g'+h].apply(lambda x:float(x<=-.04) if pd.notna(x) else np.nan)
        y=y.dropna()
        for k in ['freq','weight','price','signal','full']:
            z=f.loc[y.index,k]
            scores.append([m,h,k,len(y),y.sum(),y.mean(),z.mean(),roc_auc_score(y,z) if y.nunique()==2 else np.nan,((z-y)**2).mean()])
    x=pd.DataFrame(scores,columns='m horizon model valid losses prevalence forecast auc brier'.split())
    write(x,'scores')
    w=p[p.veto==1][['idx','full','threshold','n','last']].join(hist,on='idx')
    write(w,'alerts')
    print(x[x.model=='full'].round(3).to_string(index=False))
    rows=[]
    for (m,scope),g in hist[hist.date>='2024'].groupby(['m','plan']):
        rows.append([m,scope,len(g),g.date.nunique(),(g.contribution>0).sum(),(g.contribution<0).sum(),(g.contribution==0).sum(),g.loss.sum(),g.absent.sum()])
    write(pd.DataFrame(rows,columns='m monthly n dates won lost flat serious no_signal'.split()),'counts')
def compare():
    rows=[];tests=[]
    for m in M:
        a=rd(Z/('paths_'+m+'.csv'))
        assert len(a)==259
        a['rate']=a.fp/a.valid;a['alarm_rate']=a.alarm_fp/a.n;a['held_rate']=a.held_fp/a.held_valid
        cols='cagr dd invested target fp valid rate severe held_fp held_valid held_rate held_severe alarm_fp alarm_rate avoided winners fees'.split()
        for rule,g in a.groupby('rule'):
            base=g.iloc[0];assert base.path==0
            rows.append([m,rule,'observed',*base[cols]])
            if rule=='UNICA':continue
            u=g.iloc[1:];assert g.target.max()-g.target.min()<1e-10 and g.n.nunique()==1
            rows.append([m,rule,'random',*u[cols].mean()])
            delta=u.invested.to_numpy()-base.invested
            # Randomized mixture of neighbouring controls bracketing realized mean exposure.
            w=np.zeros(len(u))
            if np.min(abs(delta))<1e-10:
                eq=abs(delta)<1e-10;w[eq]=1/eq.sum()
            elif delta.min()<0<delta.max():
                lo=np.where(delta<0,delta,-np.inf).argmax();hi=np.where(delta>0,delta,np.inf).argmin()
                w[lo]=delta[hi]/(delta[hi]-delta[lo]);w[hi]=1-w[lo]
            if w.sum():
                assert abs(w@delta)<1e-9
                rows.append([m,rule,'adjacent',*(w@u[cols].values)])
            # Sensitivity: maximum entropy weights with one moment constraint.
            if delta.min()<-1e-10 and delta.max()>1e-10:
                from scipy.special import softmax
                b=delta/np.std(delta)
                lam=brentq(lambda x:softmax(b*x)@b,-1000,1000)
                ew=softmax(b*lam);assert abs(ew@delta)<1e-9
                rows.append([m,rule,'balanced',*(ew@u[cols].values)])
                neff=1/(ew@ew)
            else:neff=0
            tests.append([m,rule,u.cagr.nunique(),u.invested.min(),u.invested.max(),neff,*u.cagr.quantile([.05,.5,.95]),(u.cagr>base.cagr+1e-8).sum(),(u.dd>base.dd+1e-8).sum(),(u.alarm_fp<base.alarm_fp).sum()])
    x=pd.DataFrame(rows,columns=['m','rule','sample']+cols);write(x,'comparison')
    print(x[['m','rule','sample','cagr','dd','invested','fp','valid','severe','alarm_fp']].round(4).to_string(index=False))
    write(pd.DataFrame(tests,columns='m rule unique_cagr min_exp max_exp effective_n p05 median p95 better_cagr better_dd fewer_false'.split()),'distribution')
if __name__=='__main__':diagnostic();compare()
