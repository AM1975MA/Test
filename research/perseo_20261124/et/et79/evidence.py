"""One resampling index per month across all contrasts. No simulated random portfolios."""
from core79 import *
from score import rho
def bands():
    a=read('monthly')
    keys=['et79','et79p','et80','et81']
    common=a.pivot(index='month',columns='market',values=keys).dropna()
    rows=[];sens=[]
    for b in [6,3,12]:
        z=common.to_numpy();n=len(z);mu=z.mean(0)
        rng=np.random.default_rng(20261212)
        i=((rng.integers(n,size=(12000,(n+b-1)//b,1))+np.arange(b))%n).reshape(12000,-1)[:,:n]
        vals=z[i].mean(1);sd=vals.std(0,ddof=1);ok=sd>1e-14
        crit=np.quantile(np.abs((vals[:,ok]-mu[ok])/sd[ok]).max(1),.95)
        for j,(k,m) in enumerate(common.columns):
            w=crit*sd[j] if ok[j] and n>=24 else np.nan
            rows.append(dict(metric=k,market=m,n=n,block=b,point=mu[j],lo=mu[j]-w,hi=mu[j]+w,critical=crit,
                omit_best=np.sort(z[:,j])[:-1].mean(),omit_three=np.sort(z[:,j])[:-3].mean()))
    save(rows,'intervals');save([dict(month=i) for i in common.index],'common_dates')
    for k in keys:
        match=a.pivot(index='month',columns='market',values=k).dropna().index
        for m in M:
            q=a[a.market==m].dropna(subset=[k])
            views=dict(own=q,same_metric=q[q.month.isin(match)],joint=q[q.month.isin(common.index)],full=q[q.full],no_fallback=q[~q.fallback],
                       through23=q[q.month<'2024'],since24=q[q.month>='2024'],exclude_novdec23=q[~q.month.isin(['2023-11','2023-12'])])
            for nm,r in views.items():
                sens.append(dict(metric=k,market=m,sample=nm,n=len(r),avg=r[k].mean(),median=r[k].median(),omit_best=r[k].sort_values().iloc[:-1].mean(),
                                 omit_three=r[k].sort_values().iloc[:-3].mean()))
    save(sens,'sensitivity')
    print(pd.DataFrame(rows).query('block==6')[['market','metric','n','point','lo','hi']].round(7))
def attribution():
    db,_=panel();rows=[];exposure=[];choices=[]
    pred=unpack('pred')
    pred={(m,d[:7]):p.sort_values('position').reset_index(drop=True) for (m,d),p in pred.groupby(D)}
    for m in M:
        prev=None
        for key in sorted(k for k in db if k[0]==m):
            t=db[key];prior=prev;prev=set(t.selected)
            if t.dt<'2022':continue
            base=dict(market=m,month=t.mo)
            if not t.has:
                rows.append(dict(**base,status='outside'));continue
            # Distance is fixed before using either future open. Rank units and rho in [-1,1].
            g=t.g;mask=t.ii;A,B=mask;v=g.adv.rank(pct=True).to_numpy()
            feat=np.stack([g.MOM.to_numpy()/2,g.VOL.to_numpy()/2,v],axis=1)
            returns=np.diff(np.log(t.h),axis=0)
            valid=np.isfinite(returns).sum(0)>=50
            f=lambda j:np.argsort(((feat-feat[j])**2).sum(1),kind='stable')
            L,R=[np.array([k for k in f(j) if valid[k]])[:10] for j in mask]
            def corr(i,j):
                z=returns[:,[i,j]];z=z[np.isfinite(z).all(1)]
                if len(z)<45 or z.std(0).min()<1.e-12:return np.nan
                return np.corrcoef(z.T)[0,1]
            benchmark=corr(A,B);a,b=t.selected;dups=set();options=[]
            nprev=len(set(t.selected)&prior)
            for i in L:
                for j in R:
                    p=frozenset((i,j))
                    if i==j or p==frozenset(mask) or len({t.ix[i],t.ix[j]}&prior)!=nprev:continue
                    if g.cluster.iat[i]==g.cluster.iat[j]:continue
                    if pd.notna(g['isin'].iat[i]) and g['isin'].iat[i]==g['isin'].iat[j]:continue
                    dif=abs(corr(i,j)-benchmark)
                    if not np.isfinite(dif) or dif>.20:continue
                    sec=(g.macro.iat[i]==g.macro.iat[A] and g.macro.iat[j]==g.macro.iat[B])
                    options.append((min(i,j),max(i,j),sec))
            full=sorted(set((i,j) for i,j,_ in options))
            group=sorted(set((i,j) for i,j,ok in options if ok))
            item=dict(**base,n=len(full),n_sector=len(group),retained=nprev)
            ids=set(mask).union(*(set(row) for row in full))
            if not full:rows.append(dict(**item,status='no_match'));continue
            if not t.V[list(ids)].all():rows.append(dict(**item,status='incomplete'));continue
            def avg(pairs):return np.mean([.5*(t.y[i]+t.y[j]) for i,j in pairs])
            ctr=t.y[mask].mean();B0=avg(full);S=avg(group) if group else np.nan
            rows.append(dict(**item,status='partial' if not group else 'macro',pair=ctr,control=B0,sector=S,
                             gap=ctr-B0,within=ctr-S,between=S-B0))
            choices.extend(dict(**base,first=t.ix[i],second=t.ix[j],matched_macro=(i,j) in group) for i,j in full)
    save(rows,'attribution');pack(pd.DataFrame(choices),'alternatives')
    print(pd.DataFrame(rows).groupby(['market','status']).size())
    for key in sorted(k for k in pred if k[0]=='EU'):
        mo=key[1];other=('TR',mo);u=db[key];v=db[other]
        if u.dt!=v.dt or u.end!=v.end or not (u.fit and v.fit):continue
        def pool(t,f):
            a=t.g[['ticker','isin','position']].copy().assign(y=t.y,x=f.ridge,forest=f.forest)
            return a.dropna().loc[lambda q:~q['isin'].duplicated(keep=False)]
        f=pool(u,pred[key]).merge(pool(v,pred[other]),on='isin',suffixes=('_EU','_TR'),validate='1:1')
        if len(f)<10:continue
        for m in ['EU','TR']:
            y=f['y_'+m];x=f['x_'+m];r=y-y.mean();h=x-x.mean()
            exposure.append(dict(market=m,month=mo,n=len(y),max_gap=abs(f.y_EU-f.y_TR).max(),avg_gap=abs(f.y_EU-f.y_TR).mean(),
                                 rho=rho(x,y),orig=rho(-f['position_'+m],y),forest=rho(f['forest_'+m],y),
                                 mse=np.mean((r-h)**2),zero=np.mean(r**2)))
    save(pd.DataFrame(exposure,columns='market month n max_gap avg_gap rho orig forest mse zero'.split()),'shared')
    if exposure:print(pd.DataFrame(exposure).groupby('market')[['n','avg_gap','rho','orig','mse','zero']].agg(['mean','count']).to_string())
    top=unpack('top10')
    sets={k:set(e.g['isin'].dropna()) for k,e in db.items()}
    top['overlap']=[pd.notna(i) and i in sets[('TR' if m=='EU' else 'EU',mo)] for m,mo,i in zip(top.market,top.month,top['isin'])]
    top['se']=(top.relative-top.ridge)**2;top['zero']=top.relative**2;top['brier']=(top.forest-top.target)**2
    top['year']=np.where(top.month<'2024','2022-23','2024-26')
    top['level']=np.where(top.position<=2,'1-2','3-10')
    by=[]
    for col in ['overlap','liquid','year','macro','level','fallback']:
        for (m,grp),z in top.groupby(['market',col]):
            counts=z.groupby('month').size();v=z.groupby('month')[['se','zero','brier','relative']].mean().mean()
            by.append(dict(market=m,split=col,group=grp,n_row=len(z),n_month=len(counts),r2=1-v.se/v.zero if v.zero>0 else np.nan,**v.to_dict()))
    save(by,'slices')
    bins=[]
    for k in ['forest','logit']:
        fr=top.assign(bucket=pd.cut(top[k],[0,.4,.45,.50,.55,.6,1],include_lowest=True))
        for (m,b),z in fr.groupby(['market','bucket'],observed=True):
            bins.append(dict(market=m,model=k,bin=str(b),n=len(z),dates=z.month.nunique(),forecast=np.average(z[k],weights=z.weight),actual=np.average(z.target,weights=z.weight)))
    save(bins,'calibration')
    d=read('duels')
    w=d.pivot(index=['market','month'],columns='model',values=['action','gain','native','after'])
    discord=[]
    for m,z in w.groupby(level=0):
        for k in ['all','orig','ridge','f7']:
            h=z[z.action['swap']!=z.action[k]]
            gap=h.gain['swap']-h.gain[k]
            discord.append(dict(market=m,ref=k,n=len(z),different=len(h),win=(gap>1e-12).sum(),loss=(gap< -1e-12).sum(),
                     mean=gap.mean(),post=(h.after['swap']-h.after[k]).mean(),native=(h.native['swap']-h.native[k]).mean()))
    save(discord,'disagreements')
if __name__=='__main__':
    bands();attribution()
