"""AD01C. Conditional historical quantities. All prices remain outside this repo."""
from rank import *
def selected():
    ranks=read('rank_159')
    sec={k:t.set_index('ticker') for k,t in ranks.groupby(['market','date'])}
    f=get('forecasts').query('group=="BASE" and model=="LKX"')
    details=[]
    for o in f.itertuples():
        t=sec.get((o.market,o.date))
        row=dict(market=o.market,month=o.month,date=o.date,plan_end=o.end)
        details.append(row)
        if t is None:
            row.update(status='missing_date');continue
        assert t.native_end.nunique()==1
        e=t.native_end.iloc[0];r=np.expm1(t.native_logret.dropna())
        row.update(end=e,active=t.active.iloc[0],n=len(r),short=e!=o.end)
        if not {o.fav,o.other}<=set(r.index) or len(r)<10:
            row.update(status='insufficient_names');continue
        first=r[o.fav]; second=r[o.other]
        pc=(r.rank()-1)/(len(r)-1)
        row.update(status='shorter' if e!=o.end else 'full',pair_excess_pp=100*((first+second)/2-r.mean()),
                   first_excess_pp=100*(first-r.mean()),second_excess_pp=100*(second-r.mean()),
                   gap_pp=100*(first-second),pct_fav=pc[o.fav]*100,pct_second=pc[o.other]*100)
    z=save(details,'names_dates')
    summary=[]
    for label,q in [('same_end',z[z.status=='full']),('native',z[z.status.isin(['full','shorter'])])]:
        for m,t in q.groupby('market'):
            for metric in ['pair_excess_pp','gap_pp','first_excess_pp','second_excess_pp','pct_fav','pct_second']:
                y=t.set_index('month')[metric]
                summary.append(dict(market=m,sample=label,metric=metric,n=len(y),positive=(y>0).sum(),mean=y.mean(),
                    median=y.median(),early=y[y.index<'2024'].mean(),late=y[y.index>='2024'].mean(),no1=y.nsmallest(len(y)-1).mean(),
                    no3=y.nsmallest(len(y)-3).mean(),best=y.idxmax(),worst=y.idxmin()))
        v=q.pivot(index='month',columns='market',values=['pair_excess_pp','gap_pp']).reindex(M)
        good=v.notna().all(axis=1);print(label,'common',good.sum())
        if good.sum()<24: continue
        a=v[good];t=a.mean().values;dest=[]
        for l in [3,6,12]:
            idx=blocks(len(M),l);freq=np.zeros_like(idx,dtype=float)
            np.add.at(freq,(np.arange(B)[:,None],idx),1)
            w=freq[:,good.to_numpy()];w=w[w.sum(1)>0]
            b=(w@a.values)/w.sum(1,keepdims=True)
            sd=b.std(0,ddof=1);mx=(abs(b-t)/sd).max(1);c=np.quantile(mx,.95)
            for j,(metric,m) in enumerate(v.columns):
                dest.append(dict(market=m,metric=metric,block=l,n=len(a),mean=t[j],low=t[j]-c*sd[j],high=t[j]+c*sd[j]))
        save(dest,'names_bands_'+label)
    s=save(summary,'names')
    print(s[s.metric.isin(['pair_excess_pp','gap_pp'])].round(3).to_string(index=False))
def economic():
    x=get('months').query('group=="BASE"').pivot(index='month',columns=['model','market'],values='logret')
    d=(x.E14-x.UNICA)*100;best=d.mean(1).nlargest(3).index
    rows=[]
    for m in d:
        r=d[m]
        rows.append(dict(market=m,sum_pp=r.sum(),up_1bp=(r>.01).sum(),down_1bp=(r<-.01).sum(),
              up_10bp=(r>.1).sum(),down_10bp=(r<-.1).sum(),sum_2026_pp=r[r.index>='2026'].sum(),
              common_best='/'.join(best),without_common_pp=r.drop(best).sum(),best3_share=100*r.nlargest(3).sum()/r.sum(),
              worst_year_remaining_pp=r.sum()-r.groupby(r.index.str[:4]).sum().max()))
    print(save(rows,'shared_months').round(3).to_string(index=False))
    nav=pd.read_csv(TABLES/'native_nav.csv.gz')
    t=nav[nav.market=='TR'].set_index('date')
    r=np.log(t['191_15_0']/t['175_15_0'])
    p=[]
    for n in ('175','191'):
        a=get('plans_'+n).query('market=="TR"').set_index('date')
        p.append(a[['a','b']].fillna(''))
    diff=p[0].ne(p[1]).any(axis=1);assert list(diff[diff].index)==['2023-12-04']
    y=r[r.abs()>1e-10]
    v=r[r.index>='2022-01-01'];ag=v[v.index>='2024-01-01']
    nav0=t.loc['2022-01-01':,'175_15_0'];nav1=t.loc['2022-01-01':,'191_15_0']
    gap=get('proposals_191').query('market=="TR" and date=="2023-12-04"')
    assert len(gap)==1 and gap.net.isna().all()
    save([dict(plans_different=diff.sum(),date=diff[diff].index[0],first_nav_diff=y.index[0],
          first_2024=ag.index[0],cum_log_gap_pp=100*(v.iloc[-1]-v.iloc[0]),to_first_2024_pp=100*(ag.iloc[0]-v.iloc[0]),
          later_pp=100*(v.iloc[-1]-ag.iloc[0]),next_native_end=gap.end.iloc[0],to_native_end_pp=100*(v.at[gap.end.iloc[0]]-v.iloc[0]))],'TR_event')
def replication():
    a=get('forecasts').query('group=="BASE"').pivot(index='month',columns=['model','market'],values='loss')
    dif=a.LKX-a.LBON
    orig=get('bands').query('family=="loss_reduction"')
    rng=np.random.default_rng(551216);rows=[]
    for l in [6,3,12]:
        idx=(rng.integers(0,58,(B,(57+l)//l,1))+np.arange(l)).reshape(B,-1)[:,:58]%58
        # ET57 used a fixed denominator within bootstrap. Contrast a resampled ratio too.
        numerator=dif.values[idx].sum(1)
        for tag,denom in [('fixed',a.LKX.sum().values),('paired',a.LKX.values[idx].sum(1))]:
            z=numerator/denom
            obs=dif.sum().values/a.LKX.sum().values
            sd=z.std(axis=0,ddof=1);q=np.quantile((abs(z-obs)/sd).max(axis=1),.95)
            for i,m in enumerate(dif):
                v=[obs[i],obs[i]-q*sd[i],obs[i]+q*sd[i]]
                if tag=='fixed':
                    old=orig[(orig.block==l)&orig.comparison.str.startswith(m)].iloc[0]
                    np.testing.assert_allclose(v,[old.estimate,old.low,old.high],atol=1e-11,rtol=0)
                rows.append(dict(method=tag,market=m,block=l,estimate=100*v[0],low=100*v[1],high=100*v[2]))
    save(rows,'loss_bands')
    names=set(get('extensions').symbol);scores={}
    for n in ('159','175','191','D159','D191'):
        x=get('scores_'+n)
        scores[n]=x[~x.ticker.isin(names)].dropna(subset=['native_logret','ridge_raw']).set_index(['date','ticker'])
    ix=scores['159'].index
    for v in scores.values():ix=ix.intersection(v.index)
    common=get('common_rank').set_index(['universe','date','model'])
    cov=get('coverage_159').query('market=="EU"').set_index('date')
    rows=[]
    for n,v in scores.items():
        for d,t in v.loc[ix].groupby(level='date'):
            if len(t)<10:continue
            for k in ['ridge_raw','top_raw','D_LIST']:
                s=spearmanr(t[k],t.native_logret).statistic
                old=common.loc[(n,d,k)]
                assert abs(old.ic-s)<1e-10 and old.n==len(t)
                rows.append(dict(catalog=n,date=d,head=k,n=len(t),ic=s,gate=t.active.iloc[0],
                                 plan_active_f159=cov.at[d,'active']))
    assert len(rows)==len(common)
    h=save(rows,'common_EU')
    print(h[h['head']=='ridge_raw'].groupby('catalog').ic.mean())
    print(h[(h['head']=='ridge_raw')&h.plan_active_f159].groupby('catalog').ic.agg(['size','mean']))
if __name__=='__main__':
    selected();economic();replication()
