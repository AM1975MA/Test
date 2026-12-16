"""1,000 common-calendar paths for skill, not managed account performance."""
from panel import *
def two(size,rng):
    a=rng.integers(size,size=N);b=rng.integers(size-1,size=N);b+=(b>=a)
    assert np.all(a!=b)
    return a,b
def uniform(v,rng,tgt):
    i,j=two(len(v),rng)
    y=(v[i]+v[j])/2
    # Probability of beating a random unordered pair, with ties split.
    x=np.sort(v[np.isfinite(v)]);n=len(x);k=np.arange(n)
    l=np.searchsorted(x,2*(tgt-1.e-12)-x,side='left')
    r=np.searchsorted(x,2*(tgt+1.e-12)-x,side='right')
    beats=(np.maximum(l-k-1,0)+np.maximum(r-k-1,0)).sum()/2
    return y,np.mean(x),beats/(n*(n-1)/2),i,j
def run():
    data,d=reference()
    paths=[];stats=[];daily=[];draws=[];samples={};cols={}
    for sample,flag in [('common','all_valid'),('strict','all_strict'),('legacy','all_legacy')]:
        samples[sample]=set(d.loc[d[flag],'month'])
    for mi,m in enumerate(MARKETS):
        pools=[np.random.default_rng([SEED,mi,k]) for k in range(4)]
        rec={key:[] for key in ['uniform','before','matched','favorite','momentum']}
        for mo in sorted(samples['common']):
            y,r,q,pairs,top=data[m,mo]
            pair=q.mean()
            assert np.isfinite(pair)
            def add(name,target,v,mu,win,i=None,j=None):
                rec[name].append((mo,target,v,mu))
                daily.append(dict(market=m,month=mo,test=name,model=target,expected=mu,excess=target-mu,win_fraction=win,valid=np.isfinite(v).sum(),trials=len(v)))
                if i is not None:
                    draws.append(pd.DataFrame(dict(market=m,month=mo,test=name,path=np.arange(1,N+1),i=i,j=j,valid=np.isfinite(v))))
            for k,v in enumerate([y.dropna().values,y.values]):
                a,mu,w,i,j=uniform(v,pools[k],pair)
                add('before' if k else 'uniform',pair,a,mu,w,i,j)
            if pairs:
                ids=pools[2].integers(len(pairs),size=N)
                b=r.reindex([a for a,_ in pairs]).values
                c=r.reindex([a for _,a in pairs]).values
                alt=(b+c)/2;ok=np.isfinite(alt);vals=alt[ok]
                mu=vals.mean() if len(vals) else np.nan
                w=((vals<pair-1.e-12).sum()+.5*(abs(vals-pair)<=1.e-12).sum())/len(vals) if len(vals) else np.nan
                add('matched',pair,alt[ids],mu,w,ids,-1)
            else:add('matched',pair,np.full(N,np.nan),np.nan,np.nan)
            ids=pools[3].integers(2,size=N)
            add('favorite',q.iloc[0],q.values[ids],pair,float(q.iloc[0]>q.iloc[1])+.5*(q.iloc[0]==q.iloc[1]),ids,-1)
            v=r.reindex(top).values.mean() if len(top)==2 else np.nan
            add('momentum',pair,np.array([v]),v,float(pair>v) if np.isfinite(v) else np.nan)
        for key,items in rec.items():
            for sample,mask in samples.items():
                z=[r for r in items if r[0] in mask]
                mo=np.array([a[0] for a in z])
                target=np.array([a[1] for a in z]);alt=np.vstack([a[2] for a in z]);mu=np.array([a[3] for a in z])
                observed=np.isfinite(alt);n=observed.sum(0)
                assert np.all(n>0)
                paired=np.where(observed,target[:,None],np.nan)
                delta=paired-alt;log=np.log1p(paired)-np.log1p(alt)
                sim=np.nanmean(delta,axis=0);lg=np.nansum(log,axis=0)
                nc=np.isfinite(mu)
                e=target-mu;diff=e[nc]
                if sample=='common' and key!='before':
                    factor=2 if key=='favorite' else 1
                    cols[m,key]=pd.Series(factor*e,index=mo).reindex(MONTHS)
                formed=dict(sample=sample,market=m,test=key)
                df=pd.DataFrame(dict(**formed,path=np.arange(1,len(n)+1),months=n,model=np.nanmean(paired,axis=0),control=np.nanmean(alt,axis=0),edge=sim,total_log=lg,win_share=(delta>1.e-12).sum(0)/n,tie_share=(abs(delta)<=1.e-12).sum(0)/n))
                paths.append(df)
                stats.append(dict(**formed,dates=len(z),usable=nc.sum(),paths=len(n),min_n=n.min(),max_n=n.max(),missing_draws=(~observed).sum(),model=target[nc].mean(),expected=mu[nc].mean(),edge=diff.mean(),win_vs_mean=(diff>1.e-12).sum(),tied=(abs(diff)<=1.e-12).sum(),no3=np.sort(diff)[:-3].mean(),early=np.nanmean(e[mo<'2024']),late=np.nanmean(e[mo>='2024']),at_least=(sim<=1.e-12).sum(),strictly_better=(sim< -1.e-12).sum(),at_least_log=(lg<=1.e-12).sum(),p05=df.control.quantile(.05),median=df.control.median(),p95=df.control.quantile(.95),mean_rank=100*((sim>1.e-12).mean()+.5*(abs(sim)<=1.e-12).mean())))
    save(stats,'summary');save(daily,'monthly')
    compact(pd.concat(paths,ignore_index=True),'paths')
    compact(pd.concat(draws,ignore_index=True),'draws')
    x=pd.DataFrame(cols)
    assert x.shape==(58,12)
    ci(x)
def ci(x):
    means=x.mean().values;out=[]
    for l in (6,3,12):
        rng=np.random.default_rng(SEED+l)
        starts=rng.integers(len(x),size=(12000,1+(len(x)-1)//l))
        ix=(starts[:,:,None]+np.arange(l)).reshape(len(starts),-1)[:,:len(x)]%len(x)
        counts=np.zeros_like(ix,dtype=float);np.add.at(counts,(np.arange(len(starts))[:,None],ix),1)
        n=counts@x.notna().to_numpy(dtype=float);assert np.min(n)>0
        y=(counts@x.fillna(0.).values)/n
        err=y.std(axis=0,ddof=1);assert err.min()>0
        crit=np.quantile((abs(y-means)/err).max(axis=1),.95)
        for j,(m,k) in enumerate(x.columns):
            z=x.iloc[:,j].dropna()
            out.append(dict(market=m,test=k,block=l,months=len(z),wins=(z>1.e-12).sum(),edge=means[j],no3=z.nsmallest(len(z)-3).mean(),sd=err[j],critical=crit,lower=means[j]-crit*err[j],upper=means[j]+crit*err[j]))
    save(out,'bands')
def calibration():
    summary=[];dates=[];perms=[]
    for i,m in enumerate(MARKETS):
        d=pd.read_csv(P/f'et59/out/proposals_{m}.csv',parse_dates=['date','end','known'])
        for j,rule in enumerate(['F159','F191','D191']):
            h=d[d.rule.eq(rule)].sort_values('date')
            g=h[h.calibrated&h.net.notna()&h.date.ge('2022-01-01')&h.date.lt('2026-11-01')]
            pred=g.prob.values;actual=(g.net>0).values.astype(float)
            prior=[]
            for row in g.itertuples():
                start=row.date.to_period('M').start_time
                train=h[h.end.lt(start)&h.net.notna()]
                assert len(train)==row.n_local_train and train.end.max()<start
                prob=(1+(train.net>0).sum())/(2+len(train));prior.append(prob)
                dates.append(dict(market=m,rule=rule,date=row.date,end=row.end,n=len(train),last=train.end.max(),prob=row.prob,prior=prob,win=int(row.net>0),accepted=row.accepted))
            rng=np.random.default_rng([SEED,i,10+j])
            shuffle=np.stack([rng.permutation(pred) for k in range(N)])
            b=((pred-actual)**2).mean()
            bs=((shuffle-actual)**2).mean(1)
            perms.append(pd.DataFrame(dict(market=m,rule=rule,trial=np.arange(1,N+1),brier=bs)))
            summary.append(dict(market=m,rule=rule,n=len(g),wins=actual.sum(),observed=actual.mean(),forecast=pred.mean(),brier=b,local=((actual-np.array(prior))**2).mean(),coin=.25,constant_same_mean=((actual-pred.mean())**2).mean(),shuffled=bs.mean(),at_least_as_good=(bs<=b+1.e-12).sum(),accepted=g.accepted.sum(),accepted_wins=(g.accepted&(g.net>0)).sum()))
    ref=pd.read_csv(P/'et59/out/predictive.csv')
    ref=ref[ref.rule.eq(ref.base)].set_index(['market','rule'])
    for row in summary:
        t=ref.loc[row['market'],row['rule']]
        assert row['n']==t.n and abs(row['brier']-t.brier)<1.e-10
    save(summary,'calibration');save(dates,'probabilities');compact(pd.concat(perms,ignore_index=True),'permutations')
if __name__=='__main__':run();calibration()
