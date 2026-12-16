"""Measure once against the locked decisions. Results in fractions unless named pp."""
from decision import *
def bands(data,keys,family):
    x=data.pivot(index='month',columns='market',values=keys).dropna()
    rows=[];n=len(x);z=x.to_numpy()
    assert n>0
    for b in [6,3,12]:
        rng=np.random.default_rng(20261212)
        i=((rng.integers(n,size=(12000,(n+b-1)//b,1))+np.arange(b))%n).reshape(12000,-1)[:,:n]
        boot=z[i].mean(1);mu=z.mean(0);sd=boot.std(0,ddof=1);ok=sd>1.e-14
        crit=np.quantile(np.abs((boot[:,ok]-mu[ok])/sd[ok]).max(1),.95) if ok.any() else np.nan
        for j,(k,m) in enumerate(x.columns):
            w=crit*sd[j] if ok[j] and n>=24 else np.nan
            rows.append(dict(family=family,metric=k,market=m,n=n,block=b,point=mu[j],lo=mu[j]-w,hi=mu[j]+w,
                minus_best=np.sort(z[:,j])[:-1].mean(),minus_three=np.sort(z[:,j])[:-3].mean()))
    save([dict(month=mo) for mo in x.index],'dates_'+family)
    return rows
def stats(u,rule,view):
    v=u[rule].to_numpy(bool);y=u.net.to_numpy()
    return dict(market=u.market.iloc[0],view=view,rule=rule,n=len(u),yes=v.sum(),no=(~v).sum(),
        win=((y>0)&v).sum(),loss=((y<0)&v).sum(),avoided_n=((y<0)&~v).sum(),missed_n=((y>0)&~v).sum(),
        won_pp=100*np.maximum(y*v,0).sum(),lost_pp=100*np.maximum(-y*v,0).sum(),
        avoided_pp=100*np.maximum(-y*~v,0).sum(),missed_pp=100*np.maximum(y*~v,0).sum(),
        vs_keep_pp=100*(y*v).mean(),vs_all_pp=100*(-y*~v).mean(),vs_raw_pp=100*(y*(v.astype(int)-u.greedy.to_numpy(int))).mean(),
        vs_keep_zero_pp=100*(u.gross*v).mean(),vs_all_zero_pp=100*(-u.gross*~v).mean(),
        median_pp=100*np.median(y*v),regret_pp=100*(np.maximum(y,0)-y*v).mean(),
        kept_win=(y[~v]<=0).mean() if (~v).any() else np.nan,changed_win=(y[v]>0).mean() if v.any() else np.nan,
        yes_mean=100*y[v].mean() if v.any() else np.nan,no_mean=100*y[~v].mean() if (~v).any() else np.nan,
        omit_best_pp=100*np.sort(y*v)[:-1].mean(),omit_three_pp=100*np.sort(y*v)[:-3].mean())
def main():
    db,_=c.panel();f=read('forecast')
    rows=[]
    for r in f.itertuples():
        t=db[r.market,r.month];assert t.dt==r.date
        s=t.y[:10];ready=t.fit and np.isfinite(s).all()
        pair=s[:2].mean()-s[2:].mean() if ready else np.nan
        status='ok'
        if r.action==0:status=r.reason
        elif r.veto:status='veto'
        elif pd.isna(t.end):status='no_end'
        elif not t.fit:status='coverage'
        elif not t.ready:status='incomplete_universe'
        gross=np.nan
        if status=='ok':
            i,j=t.ix.get_indexer([r.challenger,r.old])
            assert min(i,j)>=0
            gross=r.weight*(t.y[i]-t.y[j])
        rows.append(dict(end=t.end,valid10=t.V[:10].sum(),coverage=t.V.mean(),status=status,pair=pair,gross=gross))
    f=pd.concat([f,pd.DataFrame(rows)],axis=1)
    f['net']=f.gross-f.cost;f['vs_keep']=f.net*f.gate;f['vs_all']=f.vs_keep-f.net
    f['result']=np.select([f.net.isna(),f.gate&(f.net>0),f.gate&(f.net<0),~f.gate&(f.net>0),~f.gate&(f.net<0)],
                          ['not_scored','win','loss','missed','avoided'],default='tie')
    u=f[f.net.notna()].copy();u['all']=True;u['keep_always']=False
    assert u.eligible.all()
    for col in ['G','C','P']:u['vote_'+col]=u[col]>1.e-12
    z=u.dropna(subset=['plus']).copy();z['win']=z.net.gt(0).astype(float);z['neutral']=.5
    for col in ['hist','basic','plus','neutral']:
        z['brier_'+col]=(z[col]-z.win)**2
    for col in ['hist','basic','neutral']:z['vs_'+col]=z['brier_'+col]-z.brier_plus
    save(f,'events');save(z[D+['win','end','month','hist','plus','basic','brier_plus','brier_hist','brier_basic','brier_neutral']],'probability')
    out=bands(u,['vs_keep','vs_all'],'economy')+bands(z,['vs_hist','vs_basic','vs_neutral'],'probability')
    save(out,'intervals')
    scores=[];pr=[];pairs=[];cov=[]
    for m in M:
        a=u[u.market==m];p=z[z.market==m]
        market=f[f.market==m]
        cov.append(dict(market=m,n=len(market),admitted=market.eligible.sum(),valid=len(a),complete=a.complete.sum(),prob=len(p),
                        n_fallback=market.fallback.sum(),**market.status.value_counts().to_dict()))
        for nm,t in [('own',a),('complete',a[a.complete]),('since24',a[a.month>='2024']),('no_fallback',a[~a.fallback]),
                     ('before24',a[a.month<'2024']),('common',a[a.month.isin(read('dates_economy').month)])]:
            for rule in ['gate','all','keep_always','greedy','both']+(['vote_G','vote_C','vote_P'] if nm=='complete' else []):
                scores.append(stats(t,rule,nm))
        for nm,t in [('own',p),('common',p[p.month.isin(read('dates_probability').month)]),('since24',p[p.month>='2024'])]:
            pr.append(dict(market=m,view=nm,n=len(t),observed=t.win.mean(),mean=t.plus.mean(),
                      **{k:t['brier_'+k].mean() for k in ['plus','basic','hist','neutral']}))
        b=market[(market.pair_votes>=0)&market.pair.notna()]
        for nm,t in [('all',b),('since24',b[b.month>='2024']),('no_fallback',b[~b.fallback])]:
            for side,q in [('yes',t[t.pair_votes>=2]),('no',t[t.pair_votes<2]),('total',t)]:
                pairs.append(dict(market=m,view=nm,confirm=side,n=len(q),wins=(q.pair>0).sum(),rate=(q.pair>0).mean(),
                    gap_pp=q.pair.mean()*100,median_pp=q.pair.median()*100,minus_three_pp=q.pair.sort_values().iloc[:-3].mean()*100))
    save(pd.DataFrame(cov).fillna(0),'coverage');save(scores,'decisions');save(pr,'brier');save(pairs,'pairs')
    print(read('coverage').to_string(index=False))
    print(read('decisions').query('view=="own" and rule=="gate"').round(3).to_string(index=False))
    print(read('pairs').query('view=="all"').round(3).to_string(index=False))
    print(read('brier').query('view=="own"').round(5).to_string(index=False))
    print(read('intervals').query('block==6').round(6).to_string(index=False))
if __name__=='__main__':main()
