"""Separate predictive accuracy, selection, sizing, execution and downstream interactions."""
from replay import *
from scipy.stats import spearmanr
GRID=pd.period_range('2022-01','2026-10',freq='M').astype(str)
def bands(df,columns,family):
    p=df.pivot(index='month',columns='market',values=columns).reindex(GRID)
    y=p.to_numpy();common=np.isfinite(y).all(1);mu=np.nanmean(y,axis=0);n=np.isfinite(y).sum(0)
    assert y.shape==(58,len(columns)*3)
    for b in (6,3,12):
        rng=np.random.default_rng(20261212)
        i=((rng.integers(58,size=(12000,(58+b-1)//b,1))+np.arange(b))%58).reshape(12000,-1)[:,:58]
        sims=np.concatenate([np.nanmean(w[i],axis=1) for w in np.array_split(y,6,axis=1)],axis=1)
        sd=np.nanstd(sims,axis=0,ddof=1)
        ok=(n>=24)&(common.sum()>=24)&(sd>1e-14)
        q=np.quantile(np.abs((sims[:,ok]-mu[ok])/sd[ok]).max(1),.95) if ok.any() else np.nan
        for j,(k,m) in enumerate(p.columns):
            a=np.sort(y[np.isfinite(y[:,j]),j]);h=q*sd[j] if ok[j] else np.nan
            yield dict(family=family,market=m,contrast=k,block=b,n=n[j],common_n=common.sum(),
                       common=y[common,j].mean(),value=mu[j],lo=mu[j]-h,hi=mu[j]+h,without_best3=a[:-3].mean(),
                       estimable=ok[j],critical=q)
def forecasts():
    old=prior('events')
    s=out('scores').merge(old[K+['spread','good','tail_new','pair_go','native_end','native_net','cost','net','cost0',
                        'cost1','cost2','cost3','status','end','old_ret','new_ret','median']],on=K,validate='1:1')
    s['cost4']=s.cost4
    u=s.dropna(subset=['spread']).copy()
    assert len(s)==154 and len(u)==146 and u.tail_new.sum()==34 and u.good.sum()==28
    assert (u.good.eq(1)&~u.pair_go).sum()==27
    assert np.allclose(u.spread,u.new_ret-u.old_ret)
    loc=[];acts=[];events=[]
    for m in M:
        sub=s[s.market==m];g=u[u.market==m]
        k=len(g)//4
        for model in MODELS:
            hi=g.sort_values([model,'date'],ascending=[False,True]).head(k)
            err=(g[model]-g.spread)**2
            loc.append(dict(market=m,model=model,n=len(g),mean_hat=g[model].mean(),mean=g.spread.mean(),
                  mse=err.mean(),mse0=(g.spread**2).mean(),skill_zero=1-err.sum()/(g.spread**2).sum(),
                  skill_105=1-err.sum()/((g.ET105-g.spread)**2).sum(),spearman=spearmanr(g[model],g.spread).statistic,
                  correct_sign=(np.sign(g[model])==np.sign(g.spread)).sum(),k=k,top_spread=hi.spread.mean(),
                  top_correct=hi.spread.gt(0).sum(),top_good=hi.good.sum(),
                  top_recovered=(hi.good.eq(1)&~hi.pair_go).sum(),top_dates='|'.join(hi.date)))
        for rule in ALL:
            f=sub[rule];valid=sub.spread.notna();go=f>0
            c=sub[['cost'+str(i) for i in range(5)]].values[np.arange(len(sub)),(4*f).astype(int)]
            exposure=f*sub.weight
            y=sub.spread*exposure
            net=y-c;native=(sub.native_net+sub.cost)*f-c
            joint=valid&native.notna();obs=go&valid
            denied=sub.good.eq(1)&~sub.pair_go
            assert np.allclose((sub.spread*sub.weight-sub.cost)[valid],sub.net[valid])
            loss=(net<0);positive=(net>0)
            acts.append(dict(market=m,rule=rule,n=valid.sum(),changes=go.sum(),measured=obs.sum(),missing=(go&~valid).sum(),
                       slots=f[valid].sum(),capital=exposure[valid].sum(),gross_spread_moved=sub.spread[obs].mean(),
                       gross_on_capital=y.mean(),fees_incremental=c[valid].mean(),net=net.mean(),
                       wins=positive.sum(),losses=loss.sum(),losses_new=(loss&~sub.pair_go).sum(),
                       wins_refused=(~go&valid&(sub.weight*sub.spread>sub.cost4)).sum(),
                       good=(obs&sub.good.eq(1)).sum(),recovered=(obs&denied).sum(),recovered_units=f[denied].sum(),
                       margin_retained=net[denied].sum(),margin_available=(sub.weight*sub.spread-sub.cost4)[denied].sum(),
                       margin_missed=(sub.weight*sub.spread-sub.cost4)[denied].sum()-net[denied].sum(),
                       joint=joint.sum(),month_common=net[joint].mean(),F7_common=native[joint].mean(),
                       monthly_pos_to_F7_neg=((net>0)&(native<0)).sum(),monthly_neg_to_F7_pos=((net<0)&(native>0)).sum(),
                       ex3=net.nlargest(3).sum(),mean_ex3=(net.sum()-net.nlargest(3).sum())/(valid.sum()-3)))
            events.append(sub[K+['old','challenger','end','native_end','status','weight','spread','good','pair_go']].assign(
                 rule=rule,fraction=f,transferred=exposure,gross=y,quote=c,net_change=net,F7=native))
    write(loc,'forecast');write(acts,'action');pack(pd.concat(events,ignore_index=True),'events')
    x=u[['market','month']].copy()
    for model in MODELS:
        se=(u[model]-u.spread)**2
        x[model+'_zero']=u.spread**2-se
        if model!='ET105':x[model+'_105']=(u.ET105-u.spread)**2-se
    write(x,'errors')
    return list(bands(x,list(x.columns[2:]),'forecast'))
def economic():
    mon=unpack('months')
    a=out('accounts')
    years=a.query("key=='hold_on'").set_index('market').years
    x=mon.pivot(index=['market','month'],columns='key',values='log').reset_index()
    deltas=x[['market','month']].copy()
    for m in MODELS[1:]:
        def adv(tag):return x[m+'_'+tag]-x['ET105_'+tag]
        ref=adv('zero_full_on')
        deltas[m+'_vs105']=ref
        deltas[m+'_gate']=adv('q75_full_on')-ref
        deltas[m+'_size']=adv('zero_half_on')-ref
        deltas[m+'_stop']=ref-adv('zero_full_off')
    for s in STOPS:deltas['dyn_'+s]=x['dynamic_'+s]-x['hold_'+s]
    deltas['dyn_stop']=deltas.dyn_on-deltas.dyn_off
    cols=list(deltas.columns[2:])
    assert len(cols)==11
    deltas[cols]=deltas[cols].mul(58/deltas.market.map(years),axis=0)
    write(deltas,'differences')
    pairs=[]
    for m in M:
        q=a.query('market==@m').set_index('key')
        for rule in ALL:
            y=q.loc[rule+'_on'];z=q.loc[rule+'_off']
            pairs.append(dict(market=m,rule=rule,CAGR_on_pp=y.change_cagr,CAGR_off_pp=z.change_cagr,
                       relative_CAGR_interaction_pp=y.change_cagr-z.change_cagr,
                       log_interaction_pp=100*((y.log-q.loc['hold_on','log'])-(z.log-q.loc['hold_off','log']))/y.years,
                       delta_dd_on=y.change_maxdd,delta_dd_off=z.change_maxdd,
                       delta_stops=y.stops-q.loc['hold_on','stops'],delta_orders=y.orders-q.loc['hold_on','orders']))
    write(pairs,'interaction')
    return list(bands(deltas,cols,'account'))
if __name__=='__main__':write(forecasts()+economic(),'bands')
