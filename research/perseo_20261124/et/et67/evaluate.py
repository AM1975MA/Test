"""ET67–69. Positive contrasts favour NETTO. All decisions use the same event calendar."""
from tools67 import *
from sklearn.metrics import roc_auc_score
def source(m):
    lab=get('labels').query("market==@m and mi>=24").sort_values('mi').set_index('month')
    assert lab.common.all() and len(lab)==58
    a=lab.rename(columns={k:'target_'+k for k in MODELS})
    d=get('decisions').query('market==@m').set_index('month')
    mask=prior('labels').query("mi>=24 and market==@m").set_index('month')
    z=a.join(d[MODELS+['DIRETTO','p_local','y_local','p_old','y_old']]).join(mask[['common','strict']].rename(columns={'common':'et63'}))
    z=z.join(prior('directions').query('market==@m').set_index('month')[['STABILE']])
    for k in MODELS:
        s=get('predictions').query('market==@m and model==@k').set_index('month')
        assert s.active.equals(z[k]) and s.index.equals(z.index)
        z['p_'+k]=s.p;z['y_'+k]=s.gain;z['joint_'+k]=s.joint
    z['y_zero']=0.;z['p_zero']=.5
    z['old_effect']=np.select([z.STABILE==1,z.STABILE==-1],[z.A75,z.B75],default=z.PARI)
    z['old_vs_pair']=z.old_effect-z.PARI
    z['old_gross_full']=-.25*z.STABILE*z.gross_BA_month
    z['old_gross_event']=-.25*z.STABILE*z.gross_BA_event
    assert z.target_NETTO.equals(z.B75) and z.target_NETTO.notna().all()
    return z
def bridge(markets):
    ans=[];episodes=[]
    for m,z in markets.items():
        w=z.STABILE!=0
        for label,u in [('all',z),('changed',z[z.reset]),('same',z[~z.reset]),('stable_on',z[w]),
                        ('stable_change',z[w&z.reset]),('stable_same',z[w&~z.reset]),('net_on',z[z.NETTO]),
                        ('skipped',z[z.MESE&~z.NETTO]),('added',z[z.NETTO&~z.MESE])]:
            summary=dict(market=m,group=label,n=len(u),positive=u.win.sum(),mean_days=u.days.mean(),
                         mean_full_days=u.full_days.mean(),flips=(score(u.target_MESE)!=u.win).sum())
            keys=['target_'+k for k in MODELS]+['old_gross_full','old_gross_event','old_vs_pair','old_effect','PARI','A75']
            for k in keys:summary[k]=u[k].mean()
            ans.append(summary)
        episodes.append(z.reset_index())
    save(ans,'bridge');save(pd.concat(episodes),'detail')
def bands(data,kind):
    a=pd.DataFrame(data)
    assert a.shape==(58,18 if kind=='prediction' else 15) and not a.isna().any().any()
    x=a.values;theta=x.mean(0);out=[]
    for b in (6,3,12):
        ids=blocks(np.random.default_rng(SEED+b),58,b,12000)
        draws=x[ids].mean(1)
        sd=draws.std(0,ddof=1);ok=sd>1e-12
        q=np.quantile((abs(draws[:,ok]-theta[ok])/sd[ok]).max(1),.95)
        for j,(m,k) in enumerate(a.columns):
            d=x[:,j]
            out.append(dict(family=kind,market=m,control=k,block=b,mean=theta[j],sd=sd[j],critical=q,
                 lower=theta[j]-q*sd[j] if ok[j] else np.nan,upper=theta[j]+q*sd[j] if ok[j] else np.nan,
                 no1=np.sort(d)[:-1].mean(),no3=np.sort(d)[:-3].mean(),best=a.index[d.argmax()] if ok[j] else None,
                 worst=a.index[d.argmin()] if ok[j] else None,distinct=(abs(d)>1e-12).sum(),
                 wins=(d>1.e-12).sum(),identical=(abs(d)<1.e-12).all()))
    return out
def metrics(markets):
    all_scores=[];acts=[];v={};checks=[];rand=[];paths=[]
    for idx,(m,z) in enumerate(markets.items()):
        y=z.B75
        for other in ['MESE','zero','local']:
            v[m,'MSE_'+other]=(z['y_'+other]-y)**2-(z.y_NETTO-y)**2
            v[m,'Brier_'+other]=(z['p_'+other]-z.win)**2-(z.p_NETTO-z.win)**2
        for sample,u in [('full',z),('common',z[z.et63]),('strict',z[z.strict])]+list(z.groupby(z.index.str[:4])):
            for k in MODELS+['old','zero','local']:
                p=u['p_'+k];value=u['y_'+k]
                w=u.win;g=u.B75
                hit=.5+.5*np.sign(p-.5)*(2*w-1)
                genuine=w!=.5
                auc=roc_auc_score(w[genuine],p[genuine]) if w[genuine].nunique()==2 else np.nan
                all_scores.append(dict(market=m,sample=sample,model=k,n=len(u),win=w.sum(),mean=g.mean(),mean_p=p.mean(),
                   mean_predicted=value.mean(),accuracy=hit.mean(),mse=((g-value)**2).mean(),mae=abs(g-value).mean(),
                   brier=((w-p)**2).mean(),auc=auc))
            for k in MODELS+['DIRETTO']:
                a=u[u[k]];n=len(a)
                acts.append(dict(market=m,sample=sample,rule=k,plans=len(u),active=n,correct=a.win.sum(),accuracy=a.win.mean(),
                     coverage=n/len(u),active_effect=a.B75.mean(),all_effect=a.B75.sum()/len(u),
                     pred_gain=a['y_'+('NETTO' if k=='DIRETTO' else k)].mean(),
                     all_after=a.target_PIANO.sum()/len(u),reset=a.reset.sum(),
                     active_no1=a.B75.nsmallest(n-1).mean() if n>1 else np.nan,
                     active_no3=a.B75.nsmallest(n-3).mean() if n>3 else np.nan))
        for k in ['MESE','ORIZZONTE','PIANO','DIRETTO']:
            eq=z[k]&z.NETTO;skip=z[k]&~z.NETTO;extra=z.NETTO&~z[k]
            checks.append(dict(market=m,comparison=k,common=eq.sum(),removed=skip.sum(),added=extra.sum(),
                 discordant=(z[k]!=z.NETTO).sum(),removed_mean=y[skip].mean(),added_mean=y[extra].mean(),
                 removed_wins=z.win[skip].sum(),added_wins=z.win[extra].sum()))
        for k in ['NETTO','MESE']:
            take=z[k].values;n=int(take.sum())
            if not n:
                rand.append(dict(market=m,rule=k,n=0));continue
            rng=np.random.default_rng([SEED,idx,100])
            for group,ids in [('random',np.array([rng.choice(58,n,replace=False) for _ in range(1000)])),
                              ('rotations',np.array([np.flatnonzero(np.roll(take,i)) for i in range(1,58)]))]:
                gains=y.values[ids].mean(1);wins=z.win.values[ids].sum(1)
                obs=y[take].mean();h=z.win[take].sum()
                rand.append(dict(market=m,rule=k,n=n,group=group,tests=len(gains),gain=obs,correct=h,
                     control=gains.mean(),p05=np.quantile(gains,.05),p95=np.quantile(gains,.95),
                     at_least_gain=(gains>=obs-1e-12).sum(),at_least_hits=(wins>=h-1.e-12).sum()))
                paths.append(pd.DataFrame(dict(market=m,rule=k,group=group,trial=np.arange(1,len(gains)+1),mean=gains,wins=wins)))
    save(all_scores,'scores');save(acts,'actions');save(checks,'changes');save(rand,'random');pack(pd.concat(paths),'trials')
    return bands(v,'prediction')
def economics(markets):
    accounts=get('accounts').query('year==2022')
    monthly=get('monthly').query('scenario=="base" and month>="2022-01"')
    v={};contrasts=[];contrib=[];gates=[]
    for m,z in markets.items():
        a=accounts.query('market==@m').set_index(['scenario','rule'])
        t=monthly.query('market==@m').pivot(index='month',columns='rule',values='logret')
        q=monthly.query('market==@m').pivot(index='month',columns='rule',values='plan')
        assert t.index.equals(z.index) and q.index.equals(t.index)
        for k in t:
            y=a.loc['base',k]
            assert abs(np.expm1(t[k].sum()/y.elapsed)-y.cagr)<1.e-11
        gate=dict(market=m,n=z.NETTO.sum(),discordant=(z.NETTO!=z.MESE).sum())
        gate['activity']=gate['n']>=10 and gate['discordant']>=5
        for other in ['MESE','zero','local']:
            gate['MSE_'+other]=((z.y_NETTO-z.B75)**2).mean()<((z['y_'+other]-z.B75)**2).mean()
            gate['Brier_'+other]=((z.p_NETTO-z.win)**2).mean()<((z['p_'+other]-z.win)**2).mean()
        for k in ['E14','UNICA','PARI','B75','MESE']:
            log=100*(t.NETTO-t[k])*58/y.elapsed
            v[m,k]=log
            r=a.xs('NETTO',level='rule');s=a.xs(k,level='rule')
            e=100*(r.cagr-s.cagr);dd=100*(r.mdd-s.mdd)
            contrasts.append(dict(market=m,control=k,base=e.base,cost=e.cost,lag=e.lag,joint=e.joint,
                        dd_gain=dd.base,worst_dd_gain=dd.min(),log_pa=log.mean(),no1=log.nsmallest(57).mean(),
                        no3=log.nsmallest(55).mean()))
            if k in ['E14','UNICA']:
                gate[k+'_return']=e.base>=.50
                gate[k+'_stress']=e.drop('base').min()>=-1.e-10
                gate[k+'_risk']=dd.min()>=-1.
                gate[k+'_no3']=log.nsmallest(55).mean()>1.e-10
            else:gate[k+'_return']=e.base>1.e-10
            for mo,value in log.items():
                contrib.append(dict(market=m,month=mo,control=k,calendar_log_pa_pp=value/58,
                     plan_log_pa_pp=100*(q.loc[mo,'NETTO']-q.loc[mo,k])/y.elapsed,
                     active=z.loc[mo,'NETTO'],plan_diff_pp=100*(np.expm1(q.loc[mo,'NETTO'])-np.expm1(q.loc[mo,k]))))
        gate['passed']=all(list(gate.values())[3:]);gates.append(gate)
    save(gates,'gates');save(contrasts,'contrasts');save(contrib,'contributions')
    return bands(v,'account')
def future():
    r=[dict(month=str(i),market=m) for i in pd.period_range('2027-01','2028-12',freq='M') for m in M]
    save([dict(**key,status='PLANNED',data_sha256='',model_commit='',known_utc='',registered_utc='',first_open='',
        A='',B='',weight_B='',p_net='',pred_gain_pp='',joint='',action='',forecast_sha256='') for key in r],'future')
    save([dict(**key,forecast_sha256='',event_date='',next_plan='',matured_utc='',event_gain_pp='',plan_gain_pp='',
        net_NAV='',E14_NAV='',UNICA_NAV='',obs_sha256='') for key in r],'future_results')
if __name__=='__main__':
    data={m:source(m) for m in M}
    bridge(data);save(metrics(data)+economics(data),'intervals');future()
