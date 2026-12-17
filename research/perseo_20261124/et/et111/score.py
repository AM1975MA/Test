"""ET111-113. Post-lock evaluation of forecasts, decisions, exposures and compounded accounts."""
from predict import *
from sklearn.metrics import roc_auc_score
GRID=pd.period_range('2022-01','2026-10',freq='M').astype(str)
def outcomes():
    old=previous('et108/out/events')
    d=read('decisions').merge(old[K+['action','weight','old','challenger','end','status','new_ret','old_ret',
         'median','spread','gross','net','native_end','native_net','relative_new','relative_old','tail_new','tail_old','good']],
             on=K+['action','weight','old','challenger'],validate='1:1')
    assert len(d)==154 and d.net.count()==146
    valid=d.net.notna()
    obs=targets(d.relative_new.values,d.relative_old.values)
    obs[~valid]=np.nan
    for i,k in enumerate(Y):d['real_'+k]=obs[:,i]
    for k in ['up','loss','ceded']:
        d['improve_'+k]=(d['real_'+k]-d['hist_'+k])**2-(d['real_'+k]-d[k])**2
    costs=d[['cost'+str(i) for i in range(5)]].values
    for k in MOD:
        f=d[k];d['paid_'+k]=costs[np.arange(len(d)),(f*4).astype(int)]
        d['net_'+k]=f*d.gross-d['paid_'+k]
        d['native_'+k]=f*(d.native_net+d.cost)-d['paid_'+k]
    d['vs_hold']=d.net_dynamic;d['vs_full']=d.net_dynamic-d.net_full;d['vs_half']=d.net_dynamic-d.net_half
    d['band']=np.floor(10*d.strong_new).clip(upper=9)
    d['strong_mix']=d.dynamic*d.real_p_strong+(1-d.dynamic)*d.real_p_old
    d['regret']=np.nanmax(np.where(valid.to_numpy()[:,None],d.gross.values[:,None]*FR-costs,0.),axis=1)-d.net_dynamic
    return d

def conditional(g):
    # Compare pairs of dates inside the same ET108 probability decile, without counting cross-markets.
    size=correct=ties=0
    for _,a in g.groupby('band'):
        i,j=np.triu_indices(len(a),1)
        if not len(i):continue
        obs=a.real_loss.to_numpy();s=a.loss.to_numpy()
        dy=obs[i]-obs[j];dx=s[i]-s[j];ok=dy!=0
        size+=ok.sum();correct+=(dy*dx>0).sum();ties+=(ok&(dx==0)).sum()
    return dict(pairs=size,correct=correct,ties=ties,concordance=(correct+.5*ties)/size if size else np.nan)

def accuracy(g):
    stats={}
    for k in Y:
        y=g['real_'+k];p=g[k];base=g['hist_'+k]
        stats[k+'_actual']=y.mean();stats[k+'_forecast']=p.mean()
        stats[k+'_mse']=((p-y)**2).mean();stats[k+'_baseline']=((base-y)**2).mean()
        if k.startswith('p_'):
            stats[k+'_auc']=roc_auc_score(y,p) if y.nunique()>1 else np.nan
    bad=g[g.spread<0]
    return dict(n=len(g),**stats,**conditional(g),bad_n=len(bad),severity_actual=bad.real_loss.mean(),
        severity_forecast=bad.severity.mean(),severity_mse=((bad.real_loss-bad.severity)**2).mean(),
        severity_baseline=((bad.real_loss-bad.hist_severity)**2).mean(),mean_d=g.spread.mean(),
        forecast_d=g.spread_hat.mean(),mse=((g.spread_hat-g.spread)**2).mean(),mse_previous=((g.sym_est-g.spread)**2).mean(),
        mse_zero=(g.spread**2).mean(),eff_min=g.eff_months.min(),eff_median=g.eff_months.median())

def measure(g,k):
    f=g[k];active=f>0;part=active&(f<1);hot=g.tail_new;good=g.good.eq(1);missing=good&~g.pair_go
    y=g['net_'+k];cost=g['paid_'+k]
    return dict(rule=k,n=len(g),n_active=active.sum(),partial=part.sum(),full=(f==1).sum(),slot_units=f.sum(),
        mean_active=f[active].mean(),mean_capital=(f*g.weight).mean(),wins=(y>0).sum(),losses=(y<0).sum(),sum_net=y.sum(),
        net=y.mean(),paid=cost.sum(),gross=(f*g.gross).sum(),won=y.clip(lower=0).sum(),lost=y.clip(upper=0).sum(),
        regret=(g.regret+g.net_dynamic-y).sum(),ex3=(y.sum()-y.nlargest(3).sum())/(len(g)-3) if len(g)>3 else np.nan,
        native_n=g['native_'+k].count(),native_sum=g['native_'+k].sum(),
        strong_n=hot.sum(),strong_held=(hot&active).sum(),strong_units=f[hot].sum(),useful_n=good.sum(),
        useful_held=(active&good).sum(),useful_profitable=(good&(y>0)).sum(),useful_units=f[good].sum(),
        recoverable=missing.sum(),recoveries=(active&missing).sum(),recovery_units=f[missing].sum(),
        useful_cash=(g.weight*f*g.good).sum(),useful_available=(g.weight*g.good).sum(),
        strong_old_cut=(g.tail_old&active).sum(),strong_old_cut_units=f[g.tail_old].sum(),
        strong_in_slot=(f*hot+(1-f)*g.tail_old).sum(),old_strong_if_keep=g.tail_old.sum(),
        old_up_surrendered=(f*g.weight*g.real_old_up).sum(),attributed_to_old=(f*g.weight*g.real_ceded).sum(),
        negative_spread=(f*g.weight*g.real_loss).sum(),new_losses=(active&~g.pair_go&(y<0)).sum(),
        giant_gain=(active&(g.net>=.05)).sum(),giant_loss=(active&(g.net<=-.05)).sum(),
        foregone=((1-f)*g.gross.clip(lower=0)).sum(),avoided=(-(1-f)*g.gross.clip(upper=0)).sum())
def summaries(d):
    u=d[d.net.notna()].copy();common=u.groupby('month').market.transform('size')==3
    assert u.tail_new.sum()==34 and u.good.sum()==28 and (u.good*(~u.pair_go)).sum()==27
    cuts=dict(full=u,common=u[common],since24=u[u.month>='2024'],no_archive=u[~u.archive&~u.fallback],
              active=u[u.dynamic>0],partial=u[u.dynamic.between(0,1,inclusive='neither')],B=u[u.sym_go])
    scores=[];actions=[]
    for key,v in cuts.items():
        for m,g in v.groupby('market'):
            scores.append(dict(sample=key,market=m,**accuracy(g)))
            for k in MOD:
                actions.append(dict(sample=key,market=m,**measure(g,k)))
    write(scores,'accuracy');write(actions,'policies')
    tables=[]
    for m in M:
        a=unpack('actions_'+m)
        tables.append(a[a.key=='dynamic_base'][['date','scheduled','action','active_days','together_days','open_weight','mean_weight','until']].assign(market=m))
    d=d.merge(pd.concat(tables).rename(columns={'action':'action_d2'}),on=K,validate='1:1')
    a=read('accounts')
    omit=a.query("why=='one'").copy()
    base=a.query("rule=='dynamic' and scenario=='base' and omit.isna()").set_index('market')
    omit['effect_pp']=100*(omit.market.map(base.cagr)-omit.cagr)
    d=d.merge(omit[['market','omit','effect_pp']].rename(columns={'omit':'date'}),on=K,how='left',validate='1:1')
    write(d,'events')
    return d
def family(v,cols,num):
    pivot=v.pivot(index='month',columns='market',values=cols).reindex(GRID)
    arr=pivot.to_numpy();n=len(arr);valid=np.isfinite(arr)
    common=valid.all(1);cnt=valid.sum(0)
    assert n==58 and arr.shape[1]==len(cols)*3
    mu=np.nanmean(arr,axis=0)
    for B in (6,3,12):
        rng=np.random.default_rng(20261212)
        i=((rng.integers(n,size=(12000,(n+B-1)//B,1))+np.arange(B))%n).reshape(12000,-1)[:,:n]
        means=np.nanmean(arr[i],axis=1)
        sd=np.nanstd(means,axis=0,ddof=1)
        ok=(cnt>=24)&(common.sum()>=24)&(sd>1e-14)
        crit=np.quantile(np.abs((means[:,ok]-mu[ok])/sd[ok]).max(1),.95) if ok.any() else np.nan
        for j,(k,m) in enumerate(pivot.columns):
            h=crit*sd[j] if ok[j] else np.nan
            yield dict(test=num,contrast=k,market=m,block=B,n=cnt[j],n_common=common.sum(),
                       common=arr[common,j].mean(),value=mu[j],se=sd[j],critical=crit,lo=mu[j]-h,hi=mu[j]+h,
                       infer=ok[j],without_best3=np.sort(arr[valid[:,j],j])[:-3].mean())

def economic():
    x=unpack('months').pivot(index=['market','month'],columns='key',values='log').reset_index()
    a=read('accounts')
    years=a[a.omit.isna()&a.scenario.eq('base')&a.rule.eq('dynamic')].set_index('market').years
    cols=['UNICA','F7','half','full','sym']
    for p in cols:
        x[p]=(x.dynamic_base-x[p+'_base'])*58/x.market.map(years)
    write(x[['market','month']+cols],'excess')
    y=x[['market','month']+[c for c in x.columns if c.endswith('_base')]].copy()
    y['year']=y.month.str[:4]
    write(y.drop(columns='month').groupby(['market','year']).sum().reset_index(),'yearly_logs')
    return x
if __name__=='__main__':
    d=summaries(outcomes());x=economic()
    write([*family(d,['improve_up','improve_loss','improve_ceded'],111),*family(d,['vs_hold','vs_half','vs_full'],112),
           *family(x,['UNICA','F7','half','full'],113)],'bands')
