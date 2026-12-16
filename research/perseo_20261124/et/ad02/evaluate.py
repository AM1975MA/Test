"""AD02. Reconcile outcomes after the decision tapes have been committed."""
from plans import *
from scipy.stats import spearmanr
def read(n):
    return pd.read_csv(OUT/(n+'.csv'),float_precision='round_trip')
def bands(data,tags,name):
    x=np.array(data,float).T
    assert x.shape==(58,len(tags))
    valid=np.isfinite(x).all(axis=1)
    if valid.sum()<24:
        print(name,'coverage below 24');return
    s=x[valid].mean(axis=0);rows=[]
    for l in [6,3,12]:
        rng=np.random.default_rng([20261216,l])
        starts=rng.integers(58,size=(12000,(57+l)//l))
        ix=(starts[:,:,None]+np.arange(l))%58
        ix=ix.reshape(12000,-1)[:,:58]
        counts=np.zeros_like(ix,dtype=float)
        np.add.at(counts,(np.arange(len(ix))[:,None],ix),1)
        w=counts[:,valid];w=w[w.sum(1)>0]
        u=(w@x[valid])/w.sum(1,keepdims=True)
        sd=u.std(axis=0,ddof=1);use=(sd>1.e-12)&(np.ptp(x[valid],axis=0)>1.e-12)
        top=(abs(u[:,use]-s[use])/sd[use]).max(1)
        crit=np.quantile(top,.95)
        for i,t in enumerate(tags):
            h=crit*sd[i] if use[i] else np.nan
            p=(1+sum(top>=abs(s[i]/sd[i])))/(1+len(top)) if use[i] else np.nan
            rows.append(dict(**t,months=valid.sum(),block=l,estimate=s[i],low=s[i]-h,high=s[i]+h,p_max=p,
                             valid_draws=len(top),family=len(tags)))
    out=save(rows,name)
    print(out[out.block==6].round(4).to_string(index=False))
def prediction():
    votes=read('votes').query('main and eligible')
    a=read('plans').query('main and rule=="V80"')
    rows=[]
    for m in MARKETS:
        with np.load(WORK/'et20/dati'/(m+'.npz'),allow_pickle=False) as t:
            prices=pd.DataFrame(t['open'],index=pd.DatetimeIndex(t['dates']),columns=t['names'])
        h=a[a.market==m].sort_values('month')
        assert h.month.tolist()==list(MONTHS)
        for rec,end in zip(h.itertuples(),list(h.date)[1:]+['2026-11-02']):
            z=votes[(votes.market==m)&(votes.date==rec.date)].sort_values('role')
            names=rec.names.split('|')
            weights=np.array(list(map(float,rec.weights.split('|'))))
            assert rec.date<end and set(names)<=set(z.ticker)
            q=prices.loc[[rec.date,end],z.ticker].where(lambda p:p>0)
            r=100*(q.iloc[1]/q.iloc[0]-1)
            bad=r.index[r.isna()]
            row=dict(market=m,month=rec.month,date=rec.date,end=end,k=rec.k,n=len(r),
                     n_missing=len(bad),missing='|'.join(bad),selected_missing=len(set(names)&set(bad)),
                     effective=rec.effective,top_votes=z.wins.max()/2000)
            if not len(bad) and z.wins.nunique()>1 and r.nunique()>1:
                ic=spearmanr(z.wins,r).statistic
                w=weights@r.loc[names].values
                v=r.loc[names].mean()
                lead=z.loc[z.wins.idxmax(),'ticker']
                row.update(ic=ic,top_hit=int(r[lead]==r.max()),top_in_k=int(r.idxmax() in names),
                    random_hit=1/len(r),random_in_k=len(names)/len(r),equal_vs_pool=v-r.mean(),
                    vote_vs_pool=w-r.mean(),vote_vs_pair=w-r.iloc[:2].mean(),
                    rank_top_pp=r[lead]-r.mean(),pair_vs_pool=r.iloc[:2].mean()-r.mean())
            rows.append(row)
    x=pd.DataFrame(rows)
    common=x.groupby('month').ic.count().eq(3)
    x['common']=x.month.map(common)
    save(x,'outcomes')
    measures=['ic','equal_vs_pool','vote_vs_pool','vote_vs_pair']
    tags=[];data=[];rows=[]
    for m in MARKETS:
        v=x[x.market==m].set_index('month').loc[MONTHS]
        for k in measures:
            tags.append(dict(market=m,metric=k));data.append(v[k])
        for mask,g in [('available',v[v.ic.notna()]),('common',v[v.common])]:
            for k in measures+['top_hit','top_in_k','random_hit','random_in_k','rank_top_pp','pair_vs_pool']:
                y=g[k];rows.append(dict(market=m,sample=mask,metric=k,n=len(y),mean=y.mean(),
                    median=y.median(),early=y[y.index<'2024'].mean(),late=y[y.index>='2024'].mean(),
                    positive=(y>0).sum(),no3=y.nsmallest(len(y)-3).mean()))
    save(rows,'predictive')
    bands(data,tags,'predictive_bands')
def plans():
    t=read('plans');rows=[]
    for main,x in [('first',t[t.main]),('all',t)]:
        for (m,r),v in x.groupby(['market','rule']):
            v=v.sort_values('date');members=[set(a.split('|')) for a in v.names]
            old=t[(t.market==m)&(t.rule=='E14')].set_index('date').loc[v.date]
            groups=[set(a.split('|')) for a in old.names]
            change=[a!=b for a,b in zip(members,groups)]
            rows.append(dict(market=m,rule=r,sample=main,n=len(v),k=v.k.mean(),minK=v.k.min(),maxK=v.k.max(),
                K1=sum(v.k==1),K2=sum(v.k==2),K3=sum(v.k==3),K4plus=sum(v.k>=4),
                k_changes=sum(np.diff(v.k)!=0),effective=v.effective.mean(),equiv=v.cor_equiv.mean(),
                name_changes=sum(change),no_anchor=sum(not a.intersection(b) for a,b in zip(members,groups)),
                no_favorite=sum(v.favorite==0),outside=v.outside.mean(),favorite=v.favorite.mean(),
                cuts=sum(v.factor<1.-1.e-10),avg_factor=v.factor.mean(),min_factor=v.factor.min(),
                ex_ante=(v.factor*v.risk_before).mean(),ref_vol=v.risk_ref.mean()))
    save(rows,'allocations')
    save(t[t.main].groupby(['market','rule','k'],as_index=False).size(),'k_distribution')
if __name__=='__main__':plans();prediction()
