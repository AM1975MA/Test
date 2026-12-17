"""ET105-107. Only run after the prediction lock. All input and output returns are decimal unless stated."""
from pair import *
from sklearn.metrics import roc_auc_score
GRID=pd.period_range('2022-01','2026-10',freq='M').astype(str)
ACT=['never','always','role','gate','b','prior','cal','ridge','pair']
PRED=['pair','role','zero','cal','ridge','netzero']
def events():
    db,_=z.panel()
    e=previous('et83/out/events')
    d=read('decisions').merge(e[K+['action','weight','old','challenger','end','gross','net','status']],
                                on=K+['action','weight','old','challenger'],validate='1:1')
    extra=[]
    for r in d.itertuples():
        t=db[r.market,r.month];i,j=t.ix.get_indexer([r.challenger,r.old])
        assert min(i,j)>=0 and (r.status=='ok')==t.ready
        y=t.y if t.ready else t.y*np.nan
        median=np.median(y[t.V]) if t.ready else np.nan
        gross=(y[i]-y[j])*r.weight
        np.testing.assert_allclose([r.gross,r.net],[gross,gross-r.cost],atol=1.e-13,rtol=0.)
        extra.append(dict(median=median,new_ret=y[i],old_ret=y[j],spread=y[i]-y[j],
                   native_end=t.native,native_net=(t.yn[i]-t.yn[j])*r.weight-r.cost,
                   relative_old=y[j]-median,relative_new=y[i]-median))
    d=pd.concat([d,pd.DataFrame(extra)],axis=1)
    assert len(d)==154 and d.net.count()==146 and d.estimate.notna().all()
    d['never_go']=False;d['always_go']=True;d['gate_go']=d.gate
    d['netzero_net']=0.;d['netzero_gross']=d.cost
    d['zero_gross']=0.;d['zero_net']=-d.cost
    d['ridge_gross']=d.raw;d['ridge_net']=d.raw-d.cost
    for p in ACT:d['gain_'+p]=d[p+'_go']*d.net
    d['tail_old']=d.relative_old>=.05
    d['tail_new']=d.relative_new>=.05
    d['tail_forgone']=d.weight*np.where(d.pair_go,d.relative_old*d.tail_old,d.relative_new*d.tail_new)
    d['regret']=d.net.clip(lower=0)-d.gain_pair
    d['diff_b']=d.gain_pair-d.gain_b
    for p in ['zero','role']:
        d['mse_'+p]=(d[p+'_gross']/d.weight-d.spread)**2-(d.estimate-d.spread)**2
    write(d,'events')
    return d

def accuracy(v,p):
    x=v[p+'_gross']/v.weight; y=v.spread
    nx=v[p+'_net'];ny=v.net
    def auc(y,x):return roc_auc_score(y>0,x) if (y>0).nunique()>1 else np.nan
    def slope(a,b):return a.cov(b)/a.var() if a.std()>1.e-12 else np.nan
    return dict(model=p,n=len(v),forecast=x.mean(),actual=y.mean(),bias=(x-y).mean(),slope=slope(x,y),
        mse=((x-y)**2).mean(),mae=(x-y).abs().mean(),auc=auc(y,x),sign=((x>0)==(y>0)).mean(),
        net_mse=((nx-ny)**2).mean(),net_mae=(nx-ny).abs().mean(),net_bias=(nx-ny).mean(),
        net_auc=auc(ny,nx),net_sign=((nx>0)==(ny>0)).mean(),net_slope=slope(nx,ny),
        net_wins=ny.gt(0).sum(),net_positive_estimates=nx.gt(1e-12).sum())

def action(v,p):
    g=v[p+'_go']; y=v.net; value=g*y
    up=y.gt(0);down=y.lt(0)
    tail=(g&v.tail_old)|(~g&v.tail_new)
    rel=np.where(g,v.relative_old,v.relative_new);paid=v.weight*rel*tail
    chosen=np.where(g,v.relative_new,v.relative_old)
    return dict(rule=p,n=len(v),go=g.sum(),wins=(g&up).sum(),losses=(g&down).sum(),
           missed=(~g&up).sum(),protected=(~g&down).sum(),mean=value.mean(),sum_net=value.sum(),
           mean_cost=(g*v.cost).mean(),sum_gross=(g*v.gross).sum(),
           won=value.clip(lower=0).sum(),lost=value.clip(upper=0).sum(),
           avoided=-y[~g&down].sum(),sacrificed=y[~g&up].sum(),regret=(y.clip(lower=0)-value).sum(),
           old_tail_sold=(g&v.tail_old).sum(),new_tail_missed=(~g&v.tail_new).sum(),
           selected_tail=(chosen>=.05).sum(),old_tail_value=paid[g].sum(),new_tail_value=paid[~g].sum(),
           tail_forgone=paid.sum(),tail_inferior=(tail&(rel>chosen)).sum(),
           tail_inferior_cost=(tail*(v.weight*(rel-chosen)).clip(lower=0)).sum(),
           disagree=(g!=v.pair_go).sum(),pair_edge=(v.gain_pair-value).sum(),
           pair_wins=(v.gain_pair>value).sum(),pair_losses=(v.gain_pair<value).sum(),
           net_without_best3=value.sum()-value.nlargest(3).sum(),
           edge_without_best3=(v.gain_pair-value).sum()-(v.gain_pair-value).nlargest(3).sum())
def summaries(d):
    u=d[d.net.notna()]
    com=u.groupby('month').market.transform('size')==3
    subsets=dict(full=u,common=u[com],from24=u[u.month>='2024'],no_fallback=u[~u.archive&~u.fallback],
                 gate=u[u.gate],warm=u[u.n99>=12],refused99=u[~u.cal_go],refused_original=u[~u.prior_go],
                 both_dates=u[u.native_net.notna()])
    scores=[];act=[];omits=[];native=[]
    for k,data in subsets.items():
        for m,v in data.groupby('market'):
            for p in PRED:scores.append(dict(sample=k,market=m,**accuracy(v,p)))
            for p in ACT:act.append(dict(sample=k,market=m,**action(v,p)))
    for m,v in u.groupby('market'):
        for r in v.itertuples():
            a=v[v.date!=r.date]
            omits.append(dict(market=m,omit=r.date,n=len(a),keep=a.gain_pair.mean(),b=a.diff_b.mean(),
                              role=a.mse_role.mean(),zero=a.mse_zero.mean()))
    for m,v in d.groupby('market'):
        for key,a in [('available',v[v.native_net.notna()]),('matched',v.dropna(subset=['native_net','net']))]:
            for p in ACT:
                g=a[p+'_go']
                native.append(dict(market=m,sample=key,rule=p,n=len(a),accepted=g.sum(),
                    earlier=(a.native_end<a.end.fillna('9999')).sum(),wins=a.native_net[g].gt(0).sum(),
                    native_sum=a.native_net[g].sum(),monthly_n=a.net[g].count(),monthly_sum=a.net[g].sum()))
    write(scores,'accuracy');write(act,'actions');write(native,'native');write(omits,'omissions')
    print(pd.DataFrame(act).query("rule=='pair' and sample=='full'").T.to_string())

def family(v,cols,num):
    pivot=v.pivot(index='month',columns='market',values=cols).reindex(GRID)
    arr=pivot.to_numpy();n=len(arr);valid=np.isfinite(arr)
    common=valid.all(1);cnt=valid.sum(0)
    assert n==58 and arr.shape[1]==6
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
    x=read('months').pivot(index=['market','month'],columns='key',values='log').reset_index()
    a=read('accounts')
    years=a[a.omit.isna()&a.scenario.eq('base')&a.rule.eq('pair')].set_index('market').years
    for p in ['UNICA','F7','gate','b','prior','role']:
        x[p]=(x.pair_base-x[p+'_base'])*58/x.market.map(years)
    write(x[['market','month','UNICA','F7','gate','b','prior','role']],'excess')
    return x
if __name__=='__main__':
    d=events();summaries(d);x=economic()
    write([*family(d,['mse_role','mse_zero'],105),*family(d,['gain_pair','diff_b'],106),
           *family(x,['UNICA','F7'],107)],'bands')
