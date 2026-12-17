"""Audit without retuning. Reconstruct probabilities, decisions and complete months."""
from forecast import *
def verify():
    clock=get('clock')
    assert (clock.last_price<clock.date).all() and (clock.plan_known<clock.date).all() and (clock.max_end<clock.quarter).all()
    f=unpack('forecasts')
    fits=json.loads((O/'parameters.json').read_text())
    for (m,dt),g in f.groupby(K):
        params=fits[m+'_'+r.quarter(dt)]
        x=g[['log_vol','vol_ratio','mom21','mom63','balance','asymmetry','jump']].values
        for k,b in params.items():
            assert b['last']<r.quarter(dt)
            inputs=np.column_stack([x[:,:2],np.abs(x[:,2:4])]) if k=='A' else x[:,:len(b['mean'])]
            z=np.clip((inputs-np.array(b['mean']))/b['sd'],-5.,5.)
            vals=1/(1+np.exp(-np.sum(np.c_[np.ones(len(z)),z]*b['beta'],axis=1))) if b['beta'] else np.full(len(z),b['freq'])
            np.testing.assert_allclose(vals[g.ok],g[k][g.ok],rtol=0,atol=1.e-12)
        for k in modes:
            np.testing.assert_allclose(g[k+'_up']+g[k+'_down'],g.A)
            np.testing.assert_allclose(g[k+'_up']-g[k+'_down'],g[k+'_score'],atol=1.e-12)
            np.testing.assert_allclose(g[k+'_est'],np.c_[g[k+'_down'],1-g.A,g[k+'_up']]@np.array(params['A']['values']),atol=1e-12)
    plan=get('plans');h=get('holders')
    for row in plan.itertuples():
        g=h[(h.market==row.market)&(h.date==row.date)].sort_values('target')
        assert len(g)==2
        for k in ['P','M']:
            expect=bool(g.target.iat[0]>0 and g.target.iat[1]>g.target.iat[0]+1e-12 and
                g[k+'_est'].iat[0]>g[k+'_est'].iat[1] and g[k+'_up'].iat[0]>g[k+'_up'].iat[1])
            assert expect==getattr(row,k)
    fixed=get('fixed')
    np.testing.assert_allclose(fixed.gross_low+fixed.gross_high,fixed.total,atol=1.e-13)
    np.testing.assert_allclose(fixed.low_relative+fixed.high_relative,fixed.total,atol=1.e-13)
    ranking=get('ranking').merge(get('pairs')[K+['ret']],on=K,how='left',validate='1:1')
    assert ranking.ret.notna().all()
    put(ranking.groupby('market',as_index=False).agg(count=('orig','size'),orig=('orig','mean'),P=('P','mean'),M=('M','mean'),V=('V','mean'),held=('ret','mean'),ic=('P_ic','mean'),best=('P_best','mean')),'top2')
    assert len(get('controls'))==24 and get('controls').max_diff.max()<1e-7
    a=get('accounts');mov=get('episodes')
    assert len(mov)==plan.P.sum() and a.err.max()<1e-7
    for m in M:
        nav=unpack('nav_'+m).set_index('date')
        orders=unpack('orders_'+m)
        for s in a[(a.market==m)&a.why.isna()].itertuples():
            v=nav.loc[s.start:,s.key]
            o=orders[(orders.date>=s.start)&(orders.key==s.key)]
            np.testing.assert_allclose(o.fee,1+o.notional.abs()*(.003 if s.scenario in ['cost','joint'] else .0015),rtol=0,atol=1e-8)
            assert len(o)==s.orders and abs(o.fee.sum()-s.fees)<1e-7
            assert abs((v.iat[-1]/v.iat[0])**(1/s.years)-1-s.cagr)<1.e-10 and abs(min(v/v.cummax()-1)-s.maxdd)<1.e-12
            log=get('months').query('key==@s.key and market==@m').log
            assert len(log)==58 and abs(log.sum()-s.log)<1.e-12
    print(get('top2').round(5).to_string(index=False))
def bands():
    a=get('predictive')
    b=get('months').pivot(index=['market','month'],columns='key',values='log').reset_index()
    for arm in ['UNICA','F7']:b['log_'+arm]=12*(b.P_base-b[arm+'_base'])
    a=a.merge(b,on=['market','month'],how='outer',validate='1:1')
    assert len(a)==174
    rows=[];sens=[]
    for fam,metrics in [('sign',['vs_M','vs_coin']),('account',['log_UNICA','log_F7'])]:
        grid=a.pivot(index='month',columns='market',values=metrics)
        assert grid.index.tolist()==pd.period_range('2022-01','2026-10',freq='M').astype(str).tolist()
        n=len(grid);same=grid.notna().all(axis=1).to_numpy();count=same.sum()
        for k,m in grid.columns:
            col=grid[k,m]
            for label,seq in [('own',col),('common',col[same]),('since24',col[col.index>='2024-01'])]:
                x=seq.dropna().to_numpy()
                sens.append(dict(metric=k,market=m,sample=label,n=len(x),point=np.mean(x),median=np.median(x),
                    no_best=np.sort(x)[:-1].mean(),no_three=np.sort(x)[:-3].mean()))
        mu=grid[same].mean().values
        for block in [6,3,12]:
            rng=np.random.default_rng(20261212)
            idx=((rng.integers(n,size=(12000,(n+block-1)//block,1))+np.arange(block))%n).reshape(12000,-1)[:,:n]
            denom=same[idx].sum(1)
            raw=grid.fillna(0.).to_numpy()*same[:,None]
            vals=raw[idx].sum(1)[denom>0]/denom[denom>0,None]
            sd=vals.std(0,ddof=1);ok=sd>1.e-14
            crit=np.quantile(np.abs((vals[:,ok]-mu[ok])/sd[ok]).max(1),.95) if ok.any() else np.nan
            for j,(k,m) in enumerate(grid.columns):
                w=crit*sd[j] if ok[j] and count>=24 else np.nan
                rows.append(dict(family=fam,metric=k,market=m,n=count,block=block,point=mu[j],lo=mu[j]-w,hi=mu[j]+w,replicates=len(vals)))
    put(rows,'bands');put(sens,'sensitivity')
    print(get('bands').query('block==6').round(5).to_string(index=False))
if __name__=='__main__':verify();bands()
