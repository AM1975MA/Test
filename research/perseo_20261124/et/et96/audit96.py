"""Cross-checks on held-out forecasts, ledgers and simultaneous intervals."""
from predict96 import *
from sklearn.linear_model import Ridge
def verify():
    x=get('inputs');p=get('predictions');y=get('targets')
    assert len(x)==492 and len(p)==348 and (x.date>x.latest_plan).all() and (x.date>x.last_price).all()
    assert y.error.max()<1e-10 and (y.end>y.date).all()
    np.testing.assert_allclose(y.net,y['add']-y.loss+y.avoid-y.give+y.other-y.fee,atol=1e-10,rtol=0)
    hist=x.merge(y[y.scope=='native'],on=ID,validate='1:1')
    fit=json.loads((O/'models.json').read_text())
    for (m,q),g in p.groupby(['market','cut']):
        h=hist[(hist.end<q)&(hist.market==m)&hist.valid].copy()
        assert h.date.nunique()==g.n.iat[0] and h.end.max()==g['last'].iat[0]<q<=min(g.date)
        assert h.groupby('date').size().eq(2).all() and (h.reason=='ok').all()
        def z(d):
            sd=h[F].values.std(0)
            return np.clip((d[F].values-h[F].values.mean(0))/np.where(sd<1.e-12,1.,sd),-5,5)
        model=Ridge(alpha=float(len(h)),solver='svd').fit(z(h),h[Y].values/h.amount.values[:,None])
        v=fit[m+'_'+q]
        np.testing.assert_allclose(model.coef_.T,v['beta'],rtol=0,atol=1e-12)
        np.testing.assert_allclose(model.intercept_,v['intercept'],rtol=0,atol=1e-12)
        valid=g[g.reason=='ok']
        pred=model.predict(z(valid)).clip(0)*valid.amount.values[:,None]
        np.testing.assert_allclose(pred,valid[['pred_'+j for j in Y]],rtol=0,atol=1e-12)
    def pick(g,rule,chosen):
        if g.reason.iat[0]!='ok':
            assert chosen==0
            return
        cost=g.cost.clip(lower=0)+g.amount*.003+2/g.prevalue
        score={'full':g.gross-cost,'free':g.gross,'only':g.recipient-cost,'smaller':-g.share}[rule]
        assert np.isfinite(score).all() and len(score)==2
        expected=g.loc[score.idxmax(),'side'] if max(score)>1e-12 and max(score)-min(score)>1e-12 else 0
        assert chosen==expected
    for _,g in p.groupby(K):
        for rule in ['full','free','only','smaller']:pick(g,rule,g[rule].iat[0])
    assert len(get('controls'))==24 and get('controls').max_error.max()<1e-7
    a=get('accounts');mov=get('episodes')
    assert len(mov)==a[(a.key=='full_base')&a.why.isna()].trades.sum() and a.error.max()<1e-7
    assert a.why.isna().sum()==72
    for m in M:
        choices=unpack('choices_'+m).merge(p[ID+['share']],on=ID,validate='m:1')
        assert len(choices)==58*2*16
        for (dt,key),g in choices.groupby(['date','key']):
            pick(g,key.split('_')[0],g.choice.iat[0])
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
    print('verified',len(fit),'fits',len(a),'accounts',len(mov),'decisions')
def bands():
    a=get('predictive')
    b=get('months').pivot(index=['market','month'],columns='key',values='log').reset_index()
    for arm in ['UNICA','F7']:b['log_'+arm]=12*(b.full_base-b[arm+'_base'])
    a=a.merge(b,on=['market','month'],how='outer',validate='1:1')
    assert len(a)==174
    rows=[];sens=[]
    for fam,metrics in [('net',['vs_zero','vs_quote']),('account',['log_UNICA','log_F7'])]:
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
