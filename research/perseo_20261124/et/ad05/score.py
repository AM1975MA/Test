"""Plan-weighted paired losses. Calendar blocks shared across markets. Economic paths are continuous."""
from forecast import *
from sklearn.metrics import roc_auc_score

PRIMARY=['persist','recover','depth']
DATES=MONTH[24:]
def weights(g):
    return 1/g.groupby('month').month.transform('size')
def blocks(k):
    rng=np.random.default_rng(20261216+k)
    n=len(DATES)
    a=rng.integers(0,n,(12000,(n+k-1)//k))
    idx=((a[:,:,None]+np.arange(k))%n).reshape(len(a),-1)[:,:n]
    return np.array([np.bincount(j,minlength=n) for j in idx],float)
def matrix(x,names):
    return x.groupby('month')[names].mean().reindex(DATES).to_numpy()
def stats():
    p=readall('forecasts').merge(readall('outcomes'),on=ID,validate='1:1')
    valid=p[(p.balance<0)&(p.span>0)].copy()
    assert len(valid)==1154
    sets={'daily':valid,'fifth':valid[valid.age==4],'full':valid[valid.span==5],
          'recent':valid[valid.month>='2024-01'],'not_yet_back':valid[valid.at_u<0]}
    scores=[];paired=[];coverage=[];cal=[];gates=[];perplan=[];values=[]
    for m in M:
        d=valid[valid.market==m]
        a=d.Percorso_cut>.0005
        b=d.Percorso_persist>d.Percorso_recover
        coverage.append(dict(market=m,predictions=(p.market==m).sum(),underwater=len(d),plans=d.month.nunique(),
            persist=int(d.persist.sum()),recover=int(d.recover.sum()),immediate=int((d.at_u>=0).sum()),
            both=int(((d.persist==1)&(d.recover==1)).sum()),value=a.sum(),risk=b.sum(),joint=(a&b).sum()))
        for name,g in [('value',d[a]),('risk',d[b]),('other',d[~(a|b)]),('all',d)]:
            gates.append(dict(market=m,gate=name,n=len(g),plans=g.month.nunique(),
                **{col:g[col].mean() for col in ['balance','depth','rise','finish','persist','recover','cut','Percorso_cut','Percorso_persist','Percorso_recover','back']}))
        for target in ['cut','back']:
            z=d.sort_values('Percorso_'+target)
            for i,g in enumerate(np.array_split(z.index.to_numpy(),4)):
                ss=d.loc[g]
                values.append(dict(market=m,side=target,quartile=i+1,n=len(ss),pred=ss['Percorso_'+target].mean(),
                                   realized=ss[target].mean(),positive=(ss[target]>0).mean()))
        for target in ['persist','recover']:
            for model in MODELS:
                h=model+'_'+target
                for l,w in d.groupby(pd.cut(d[h],bins=np.arange(0.,1.01,.2),include_lowest=True,labels=False),observed=True):
                    wt=weights(d).loc[w.index]
                    cal.append(dict(market=m,model=model,target=target,low=.2*l,n=len(w),
                        estimate=np.average(w[h],weights=wt),actual=np.average(w[target],weights=wt)))
    for scope,frame in sets.items():
        for m in M:
            d=frame[frame.market==m].copy()
            for target in TARGETS:
                g=d.dropna(subset=[target])
                if len(g)==0:continue
                w=weights(g)
                for model in MODELS:
                    est=g[model+'_'+target]
                    err=(g[target]-est).abs()**(2 if target in BINARY else 1)
                    scores.append(dict(scope=scope,market=m,model=model,target=target,n=len(g),plans=g.month.nunique(),
                        actual=np.average(g[target],weights=w),pred=np.average(est,weights=w),loss=np.average(err,weights=w),
                        auc=roc_auc_score(g[target],est,sample_weight=w) if target in BINARY and g[target].nunique()>1 else np.nan))
                    if target in PRIMARY:
                        d[model+'Loss_'+target]=err
                if target in PRIMARY:
                    d[target]=d['PercorsoLoss_'+target]-d['StatoLoss_'+target]
            if scope=='daily':
                perplan.extend(d.groupby('month')[PRIMARY].mean().assign(market=m).reset_index().to_dict('records'))
    pp=pd.DataFrame(perplan)
    mats=[matrix(pp[pp.market==m],PRIMARY) for m in M]
    for k in (3,6,12):
        W=blocks(k)
        market_means=[];market_draws=[]
        for m,A in zip(M,mats):
            counts=W@np.isfinite(A).astype(float)
            assert counts.min()>0
            boot=(W@np.nan_to_num(A))/counts
            market_draws.append(boot)
            market_means.append(np.nanmean(A,axis=0))
        for m,mu,s in zip(M+['equal'],market_means+[np.mean(market_means,axis=0)],market_draws+[np.mean(market_draws,axis=0)]):
            std=s.std(0,ddof=1)
            critical=np.quantile((abs(s-mu)/std).max(1),.95)
            for j,name in enumerate(PRIMARY):
                paired.append(dict(market=m,target=name,block=k,point=mu[j],low=mu[j]-critical*std[j],
                                   high=mu[j]+critical*std[j],critical=critical,boot_better=(s[:,j]<0).mean()))
    for v,n in [(scores,'metrics'),(paired,'paired'),(coverage,'coverage'),(cal,'calibration'),(gates,'gates'),
                (values,'value_quartiles'),(pp,'paired_months')]:save(v,n)

def economics():
    g=pd.concat([get('monthly.csv.gz'),get('reentry_monthly.csv.gz')])
    s=pd.concat([get('accounts'),get('reentry_accounts')])
    assert not g.duplicated(['market','rule','scenario','month']).any()
    summaries=[];tests=[];effects=[]
    pairs=[('Percorso','E14'),('Percorso','Blocco'),('Stato','E14'),('SoloValore','E14'),('Live','E14'),
           ('Rientro','Pari'),('Rientro','Cinque'),('Rientro','Live'),('Rientro','E14'),('Cinque','E14'),('Pari','E14')]
    weights={k:blocks(k) for k in [3,6,12]}
    for m in M:
        for sc in SC:
            y=g[(g.market==m)&(g.scenario==sc)].pivot(index='month',columns='rule',values='log_return').loc[DATES]
            assert y.notna().all().all()
            r=s[(s.market==m)&(s.scenario==sc)&(s.year==2022)].set_index('rule')
            for a,b in pairs:
                delta=y[a]-y[b]
                key=dict(market=m,scenario=sc,rule=a,ref=b)
                summaries.append(dict(**key,mean_log=delta.mean(),cagr=r.cagr[a]-r.cagr[b],mdd=r.mdd[a]-r.mdd[b],
                    orders=int(r.orders[a]-r.orders[b]),cost_pa=r.cost_pa[a]-r.cost_pa[b],
                    best=delta.idxmax(),worst=delta.idxmin(),best_log=delta.max(),worst_log=delta.min(),
                    ex_best=(delta.sum()-delta.max())/57,ex_worst=(delta.sum()-delta.min())/57))
                if sc in ('base','joint'):
                    for mo,v in delta.items():
                        effects.append(dict(**key,month=mo,log_diff=v))
                    for k,W in weights.items():
                        values=W@delta.to_numpy()/len(delta)
                        lo,hi=np.quantile(values,[.025,.975])
                        tests.append(dict(**key,block=k,mean_log=delta.mean(),low=lo,high=hi,positive=(values>0).mean()))
    save(summaries,'effects')
    save(tests,'economics_boot')
    save(effects,'contributions.csv.gz')
if __name__=='__main__':
    stats()
    economics()
