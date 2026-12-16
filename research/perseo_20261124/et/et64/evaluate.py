"""Prediction and account families. Positive contrasts favour REL or STABILE."""
from shared import *
from sklearn.metrics import roc_auc_score
def boot(v,family):
    x=pd.DataFrame(v)
    assert x.shape==(58,12 if family=='forecast' else 15) and not x.isna().any().any()
    z=x.to_numpy()
    theta=z.mean(0)
    out=[]
    for b in [6,3,12]:
        draw=blocks(np.random.default_rng(SEED+b),58,b,12000)
        vals=z[draw].mean(axis=1)
        sd=vals.std(0,ddof=1)
        use=sd>1e-12
        crit=np.quantile((abs(vals[:,use]-theta[use])/sd[use]).max(1),.95)
        for j,(m,k) in enumerate(x.columns):
            d=z[:,j]
            out.append(dict(family=family,market=m,control=k,block=b,mean=theta[j],sd=sd[j],critical=crit,
                     lower=theta[j]-crit*sd[j] if use[j] else np.nan,upper=theta[j]+crit*sd[j] if use[j] else np.nan,
                     no_best=np.sort(d)[:-1].mean(),no3=np.sort(d)[:-3].mean(),best=x.index[d.argmax()],worst=x.index[d.argmin()],
                     wins=(d>1e-12).sum(),distinct=(abs(d)>1e-12).sum()))
    return out
def accuracy(d,y):return .5+.5*d*(2*y-1)
def scores(z):
    y=z.win.values
    assert np.isin(y,[0.,1.]).all()
    return dict(n=len(z),a_won=y.sum(),p_mean=z.p.mean(),auc=roc_auc_score(y,z.p),
            acc=accuracy(np.sign(z.p.values-.5),y).mean(),brier=((z.p-z.win)**2).mean(),
            br50=((.5-z.win)**2).mean(),brfreq=((z.p_ref-z.win)**2).mean(),
            mse=((z.gap_hat-z.gap)**2).mean(),null_mse=(z.gap**2).mean(),gap_mae=abs(z.gap_hat-z.gap).mean(),
            amp_mse=((z.abs_hat-z.gap.abs())**2).mean(),amp_null=((z.abs_ref-z.gap.abs())**2).mean(),
            width=(z.hi-z.lo).mean(),coverage=((z.gap>=z.lo)&(z.gap<=z.hi)).mean(),loo_flip=z.loo_flip.mean(),
            loo_gap_flip=z.loo_gap_flip.mean(),loo_max_change=z.loo_dp.max())
def joined():
    cols=['mi','market','month','date']
    data=get('labels').query('mi>=24')
    f=get('forecasts').merge(data,on=cols,validate='many_to_one')
    d=get('directions').merge(data,on=cols,validate='one_to_one')
    assert len(f)==522 and len(d)==174
    return f,d
def predictive(f,d):
    scores_all=[];v={};year=[];changes=[];st=[]
    for m in M:
        sub=f[f.market==m]
        for rule,r in sub.groupby('model'):
            for sample,q in [('main',r),('common',r[r.common]),('strict',r[r.strict])]:
                scores_all.append(dict(market=m,sample=sample,model=rule,**scores(q)))
            for y,q in r.groupby(r.month.str[:4]):
                year.append(dict(market=m,year=y,model=rule,n=len(q),brier=((q.p-q.win)**2).mean(),
                      correct=accuracy(np.sign(q.p-.5),q.win).sum(),mse=((q.gap_hat-q.gap)**2).mean()))
        a=sub.query("model=='REL'").set_index('month').sort_index()
        alt=sub.query("model=='BASE'").set_index('month').sort_index()
        for k,r in [('BASE',alt.p),('50%',.5),('local',a.p_ref)]:
            v[m,'Brier_'+k]=(r-a.win)**2-(a.p-a.win)**2
        v[m,'MSE_zero']=a.gap**2-(a.gap_hat-a.gap)**2
        active=d.query('market==@m').set_index('month').sort_index()
        for k in ['BASE','REG','FAVORITO','MOM63']:
            diff=active.DIRETTO!=active[k]
            for month,u in active[diff].iterrows():
                changes.append(dict(market=m,control=k,month=month,baseline=u[k],REL=u.DIRETTO,won=accuracy(u.DIRETTO,u.win),
                      gross_pp=(u.DIRETTO-u[k])*u.gap*.25,p=u.p,p_BASE=alt.loc[month,'p']))
        stab=get('stability').query('market==@m')
        st.append(dict(market=m,mean_direction=stab.dir_confirm.mean(),mean_margin=stab.sign_confirm.mean(),
                    mean_threshold=stab.above_threshold.mean(),mean_joint=stab.joint.mean(),
                    favorite_momentum_disagree=(active.FAVORITO!=active.MOM63).sum(),
                    stable_A=(active.STABILE==1).sum(),stable_B=(active.STABILE==-1).sum(),
                    marginal_A=(active.MARGINE==1).sum(),marginal_B=(active.MARGINE==-1).sum()))
    save(scores_all,'scores');save(year,'forecast_years');save(changes,'reversals');save(st,'diagnostics')
    return boot(v,'forecast')
def random_controls(d):
    result=[];matched=[];paths=[];src=pd.read_csv(P/'et63/out/summary.csv')
    for mi,m in enumerate(M):
        a=d.query('market==@m').sort_values('mi').reset_index(drop=True)
        rand=1-2*np.random.default_rng([SEED,mi,100]).integers(2,size=(58,1000))
        prev=1-2*np.random.default_rng([631216,mi,3]).integers(2,size=(51,1000))
        for sample,z,draw in [('main',a,rand),('common',a[a.common],prev),('strict',a[a.strict],prev[a[a.common].strict.values])]:
            y=z.win.values;g=z.gap.values;pair=z.mean_return.values
            for rule in ['FAVORITO','MOM63','BASE','REG','DIRETTO','MARGINE','STABILE']:
                direction=z[rule].values
                active=direction!=0;n=active.sum()
                gain=.25*direction*g
                correct=accuracy(direction[active],y[active]).sum()
                row=dict(market=m,sample=sample,rule=rule,months=len(z),active=n,correct=correct,
                    accuracy=correct/n if n else np.nan,mean_gross=(pair+gain).mean(),mean_pair=pair.mean(),
                    active_edge=gain[active].mean() if n else np.nan,edge=gain.mean(),no3=np.sort(gain)[:-3].mean(),
                    active_gross=(pair+gain)[active].mean() if n else np.nan)
                if n:
                    edges=.25*(draw[active]*g[active,None]).sum(0)/len(z)
                    hits=accuracy(draw[active],y[active,None]).sum(0)
                    row.update(at_least_return=(edges>=gain.mean()-1e-11).sum(),at_least_hits=(hits>=correct-1.e-11).sum(),
                         q05=np.quantile(edges,.05),q95=np.quantile(edges,.95))
                    if rule=='FAVORITO' and sample!='main':
                        assert row['at_least_return']==src.query("sample==@sample and market==@m and test=='favorite'").iloc[0].at_least
                    paths.append(pd.DataFrame(dict(market=m,sample=sample,rule=rule,trial=np.arange(1000)+1,
                                 gross=pair.mean()+edges,correct=hits)))
                result.append(row)
        pool=np.where(a.MARGINE!=0)[0];act=np.where(a.STABILE!=0)[0];n=len(act)
        assert set(act)<=set(pool) and n>0
        top=pool[np.argsort(-abs(a.p.values[pool]-.5),kind='stable')[:n]]
        rng=np.random.default_rng([SEED,mi,101])
        pick=np.array([rng.choice(pool,n,replace=False) for _ in range(1000)])
        gain=.25*a.MARGINE.values*a.gap.values
        hits=accuracy(a.MARGINE.values,a.win.values)
        for name,ids in [('STABILE',act),('CONFIDENCE',top)]:
            matched.append(dict(market=m,rule=name,pool=len(pool),n=n,overlap=len(set(act)&set(ids)),hits=hits[ids].sum(),
                    active_edge=gain[ids].mean(),edge=gain[ids].sum()/58,
                    random_mean=gain[pick].mean(),at_least_return=(gain[pick].mean(1)>=gain[ids].mean()-1e-11).sum(),
                    at_least_hits=(hits[pick].sum(1)>=hits[ids].sum()).sum(),months='|'.join(a.month.values[ids])))
        paths.append(pd.DataFrame(dict(market=m,sample='matched',rule='MARGINE',trial=np.arange(1000)+1,
                     gross=a.mean_return.mean()+gain[pick].sum(1)/58,correct=hits[pick].sum(1))))
    save(result,'monkeys');save(matched,'equal_count');pack(pd.concat(paths,ignore_index=True),'random')
def economic():
    x=get('accounts').query('year==2022')
    l=get('monthly').query("scenario=='base' and month>='2022-01'")
    v={};contrasts=[];explain=[]
    for m in M:
        a=x.query("market==@m").set_index(['scenario','rule'])
        t=l.query('market==@m').pivot(index='month',columns='rule',values='logret')
        assert len(t)==58
        for rule in t:
            y=a.loc['base',rule]
            assert abs(np.expm1(t[rule].sum()/y.elapsed)-y.cagr)<1.e-11
        for k in ['PARI','E14','UNICA','DIRETTO','MARGINE']:
            v[m,k]=100*(t.STABILE-t[k])*58/y.elapsed
            for mo,value in v[m,k].items():
                explain.append(dict(market=m,control=k,month=mo,contribution_log_pa_pp=value/58,
                                    ret_pp=100*(np.expm1(t.loc[mo,'STABILE'])-np.expm1(t.loc[mo,k]))))
            r=a.xs('STABILE',level='rule');s=a.xs(k,level='rule')
            e=100*(r.cagr-s.cagr);dd=100*(r.mdd-s.mdd)
            contrasts.append(dict(market=m,control=k,base=e.base,cost=e.cost,lag=e.lag,joint=e.joint,
                              mdd_gain=dd.base,advantage=e.base>=.50,stress=e.drop('base').min()>=0,risk=dd.base>=-1))
    save(contrasts,'contrasts');save(explain,'contributions')
    return boot(v,'account')
def future():
    rows=[]
    for month in pd.period_range('2027-01','2028-12',freq='M'):
        for m in M:
            rows.append(dict(month=str(month),market=m,status='PLANNED',data_sha256='',model_commit='',known_utc='',
                registered_utc='',first_open='',A='',B='',p_BASE='',p_REL='',gap_hat_pp='',joint='',weight_A='',forecast_sha256=''))
    save(rows,'future_schedule')
    save([dict(month=r['month'],market=r['market'],forecast_sha256='',matured_utc='',next_open='',gap_pp='',
        reset_at='',net_STABILE='',net_PARI='',net_E14='',net_UNICA='',source_sha256='') for r in rows],'future_outcomes')
if __name__=='__main__':
    f,d=joined()
    bands=predictive(f,d)
    random_controls(d)
    save(bands+economic(),'bands')
    future()
