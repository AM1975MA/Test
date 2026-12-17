"""ET108-110. Outcomes after the forecast lock. Returns in decimal form unless labelled."""
from forecast import *
from sklearn.metrics import roc_auc_score
GRID=pd.period_range('2022-01','2026-10',freq='M').astype(str)
ACT=['keep','always','b','pair','adj','bare','sym']
def merge():
    old=previous('et105/out/events')
    d=read('decisions').merge(old[K+['action','end','status','new_ret','old_ret','median','spread','gross','net',
               'native_end','native_net','relative_new','relative_old','tail_new','tail_old']],on=K+['action'],validate='1:1')
    db,_=z.panel()
    details=[]
    for r in d.itertuples():
        t=db[r.market,r.month];assert t.ready==(r.status=='ok')
        if not t.ready: continue
        i,j=t.ix.get_indexer([r.challenger,r.old])
        assert min(i,j)>=0 and any((t.sw==[i,j]).all(1))
        a,b=t.sw.T;y=t.y;other=a[(b==j)&(a!=i)]
        assert len(other)>0 and t.dt==r.date
        mes=np.median(y[t.V]);delta=y[i]-y[j]
        np.testing.assert_allclose([r.new_ret,r.old_ret,r.median,r.gross,r.net],
          [y[i],y[j],mes,delta*r.weight,delta*r.weight-r.cost],atol=1.e-13,rtol=0.)
        details.append(dict(market=t.m,date=t.dt,candidates=len(a),alt_same=len(other),
                all_pairs=(y[a]-y[b]).mean(),lift_new=y[i]-y[a].mean(),lift_old=y[b].mean()-y[j],
                other_spread=y[other].mean()-y[j],lift_same=y[i]-y[other].mean(),lift=delta-(y[a]-y[b]).mean()))
    d=d.merge(pd.DataFrame(details),on=K,how='left',validate='1:1')
    assert len(d)==154 and d.net.count()==146
    d['strong']=d.tail_new.where(d.net.notna()).astype(float)
    d['useful']=(d.tail_new&(d.spread>0)).where(d.net.notna()).astype(float)
    d['good']=(d.tail_new&(d.net>0)).where(d.net.notna()).astype(float)
    d['brier_gain']=(d.freq_useful-d.useful)**2-(d.useful_new-d.useful)**2
    d['mse_pair']=(d.estimate-d.spread)**2-(d.sym_est-d.spread)**2
    d['mse_zero']=d.spread**2-(d.sym_est-d.spread)**2
    d['keep_go']=False;d['always_go']=True
    d['capture_gain']=d.good*(d.sym_go.astype(int)-d.pair_go.astype(int))
    d['vs_hold']=d.net*d.sym_go;d['vs_pair']=d.vs_hold-d.net*d.pair_go
    d['regret']=d.net.clip(lower=0)-d.vs_hold
    d['change']=np.select([d.sym_go&d.pair_go,d.sym_go, d.pair_go],['both','reopened','closed'],default='neither')
    d['relative_chosen']=np.where(d.sym_go,d.relative_new,d.relative_old)
    d['strong_selected']=(d.relative_chosen>=.05).where(d.net.notna()).astype(float)
    status=[]
    for m in M:
        dec=unpack('actions_'+m)
        a=dec.query("key=='sym_base'").copy()
        status.append(a[['date','scheduled','action','active_days','bought','open_weight','effective_end']].assign(market=m))
    d=d.merge(pd.concat(status).rename(columns={'action':'action_d2'}),on=K,validate='1:1')
    assert len(d)==154 and (d.action_d2.eq(0)|d.action_d2.eq(d.action)).all()
    write(d,'events')
    return d

def auc(y,x):return roc_auc_score(y,x) if y.nunique()>1 else np.nan
def measure(g,go):
    h=g[go];y=g.net;v=go*y
    old=g.pair_go;hot=g.tail_new;good=g.good.eq(1)
    return dict(n=len(g),go=len(h),strong=hot.sum(),caught=h.tail_new.sum(),available=good.sum(),caught_useful=h.good.sum(),
            returned=(go&~old&good).sum(),given_back=(~go&old&good).sum(),
            recalled=(go&good).sum()/max(1,good.sum()),expected_good=good.mean()*len(h),
            correct_changes=h.net.gt(0).sum(),bad_changes=h.net.lt(0).sum(),uncovered=(go&~old&(y<0)).sum(),
            reopened_net=y[go&~old].sum(),reopened_loss=y[go&~old&(y<0)].sum(),
            sold_strong=h.tail_old.sum(),sold_strong_loss=(h.tail_old&(h.net<0)).sum(),
            selected_strong=(go&hot|~go&g.tail_old).sum(),selected_if_keep=g.tail_old.sum(),
            added_strong=(go&hot&~g.tail_old).sum(),lost_strong=(go&~hot&g.tail_old).sum(),
            win_tail=h.net.ge(.05).sum(),loss_tail=h.net.le(-.05).sum(),
            won=v.clip(lower=0).sum(),lost=v.clip(upper=0).sum(),net=v.sum(),mean=v.mean(),gross=h.gross.sum(),
            tail_won=y[go&good].sum(),tail_missed=y[~go&good].sum(),protected=-y[(~go)&(y<0)].sum(),
            regret=(y.clip(lower=0)-v).sum(),native_n=h.native_net.count(),native_net=h.native_net.sum(),
            mean_ex3=(v.sum()-v.nlargest(3).sum())/(len(g)-3) if len(g)>3 else np.nan)

def summary(d):
    u=d[d.net.notna()].copy()
    common=u.groupby('month').market.transform('size')==3
    cuts=dict(full=u,common=u[common],since24=u[u.month>='2024'],no_archive=u[~u.archive&~u.fallback],
              reopened=u[u.change=='reopened'],native_valid=u[u.native_net.notna()])
    scores=[];actions=[];budgets=[];equal=[];analyses=[]
    for key,v in cuts.items():
        for m,g in v.groupby('market'):
            lab=dict(sample=key,market=m,n=len(g))
            scores.append(dict(**lab,proposal=g.spread.mean(),universe=g.all_pairs.mean(),same_holder=g.other_spread.mean(),
                  premium=g.lift.mean(),premium_new=g.lift_new.mean(),premium_old=g.lift_old.mean(),premium_same=g.lift_same.mean(),
                  premium_ex3=g.lift.sort_values().iloc[:-3].mean(),n_positive_lift=(g.lift>0).sum(),
                  brier_useful=((g.useful_new-g.useful)**2).mean(),brier_freq=((g.freq_useful-g.useful)**2).mean(),
                  brier_strong=((g.strong_new-g.strong)**2).mean(),brier_strong_freq=((g.freq_strong-g.strong)**2).mean(),
                  auc_useful=auc(g.useful,g.useful_new),auc_vol=auc(g.useful,g.vol_gap),auc_strong=auc(g.strong,g.strong_new),
                  predicted=g.useful_new.mean(),realized=g.useful.mean(),strong_pred=g.strong_new.mean(),strong_real=g.strong.mean(),
                  net_pair=auc(g.net>0,g.pair_net),net_adj=auc(g.net>0,g.adj_net),net_sym=auc(g.net>0,g.sym_net),
                  mse_pair=((g.estimate-g.spread)**2).mean(),mse_adj=((g.adj_est-g.spread)**2).mean(),
                  mse_sym=((g.sym_est-g.spread)**2).mean(),mse_zero=(g.spread**2).mean(),
                  mean_shift=g['shift'].mean(),bias_pair=(g.estimate-g.spread).mean(),bias_adj=(g.adj_est-g.spread).mean()))
            for rule in ACT:
                actions.append(dict(sample=key,market=m,rule=rule,**measure(g,g[rule+'_go'])))
            if key=='full':
                k=int(g.sym_go.sum());pair_k=int(g.pair_go.sum())
                budgets.append(dict(market=m,n=len(g),strong=g.strong.sum(),old_k=pair_k,
                          max_old=min(pair_k,g.strong.sum()),expected_old=pair_k*g.strong.mean(),
                          new_k=k,max_new=min(k,g.strong.sum()),expected_new=k*g.strong.mean()))
                flags={'sym':g.sym_go}
                for p,metric in [('pair','pair_net'),('adj','adj_net'),('oracle','net'),('oracle_good','good')]:
                    ids=g.sort_values([metric,'date'],ascending=[False,True]).head(k).index
                    flags[p]=pd.Series(g.index.isin(ids),index=g.index)
                for rule,go in flags.items():
                    assert go.sum()==k
                    equal.append(dict(market=m,rule=rule,**measure(g,go)))
                analyses.append(g[K].assign(**flags))
    write(scores,'forecast_metrics');write(actions,'policies');write(budgets,'capacity')
    write(equal,'equal_activity');write(pd.concat(analyses),'equal_flags')
    attrs=[]
    for m,g in u.groupby('market'):
        for label,flag in [('useful',g.good.eq(1)),('wins_other',(g.net>0)&~g.tail_new),
                         ('loss_old_strong',(g.net<0)&g.tail_old),('loss_other',(g.net<0)&~g.tail_old)]:
            for tag,b in [('accepted',g.sym_go),('reopened',g.sym_go&~g.pair_go),('declined',~g.sym_go)]:
                h=g[flag&b]
                attrs.append(dict(market=m,group=label,scope=tag,n=len(h),net=h.net.sum(),native_net=h.native_net.sum()))
    write(attrs,'attribution')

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
    years=a[a.omit.isna()&a.scenario.eq('base')&a.rule.eq('sym')].set_index('market').years
    for p in ['UNICA','F7','pair','adj']:
        x[p]=(x.sym_base-x[p+'_base'])*58/x.market.map(years)
    write(x[['market','month','UNICA','F7','pair','adj']],'excess')
    return x
if __name__=='__main__':
    d=merge();summary(d);x=economic()
    write([*family(d,['brier_gain','mse_pair','mse_zero'],108),*family(d,['capture_gain','vs_hold','vs_pair'],109),
           *family(x,['UNICA','F7'],110)],'bands')
    write([*family(d,['lift','lift_same'],0)],'selection_bands')
