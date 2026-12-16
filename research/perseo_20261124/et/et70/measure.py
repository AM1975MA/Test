"""ET71 and ET72. Forecast quality, simultaneous intervals and economic tests."""
from base70 import *
from scipy.stats import rankdata
from scipy.special import xlogy
SEED=701216
def bands(data,kind):
    a=pd.DataFrame(data)
    assert a.shape==(58,8 if kind=='prediction' else 9) and not a.isna().any().any()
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

def values():
    a=get('forecast').merge(get('labels'),on=K,validate='one_to_one')
    a=a.merge(old.get('labels')[K+['B75','PIANO']].rename(columns={'PIANO':'gain_end'}),on=K,validate='one_to_one')
    a['FUTURO']=a.NETTO & ~a.reset.astype(bool)
    a['avoided']=a.NETTO & a.alarm
    a['delta_filter']=np.where(a.avoided,-a.B75,0.)
    a['result']=np.select([a.reset.astype(bool)&a.alarm,a.alarm,a.reset.astype(bool)],['TP','FP','FN'],'TN')
    save(a,'detail')
    return {m:a.query('market==@m').set_index('month').sort_index() for m in M}
def metric(x,p):
    y=x.reset;u=x[p];v=x['lost_'+p]
    assert u.between(0,1).all()
    return dict(Brier=(y-u)**2,Log=-xlogy(y,u)-xlogy(1-y,1-u),MSE=(x.lost-v)**2)
def auc(y,u):
    n=y.sum();d=len(y)-n
    return (rankdata(u)[y==1].sum()-n*(n+1)/2)/(n*d) if n*d else np.nan
def compute(data):
    tab=[];alarms=[];rotation=[];ranges=[];u={};active=[]
    for m,z in data.items():
        modes=['STORIA','RECENTE','PIANO','TEMPO','SENZA_ROSA','GREZZA','MAI']
        valid=z.reset.nunique()>1
        if valid:
            best=metric(z,'PIANO')
            for k in ['STORIA','RECENTE','TEMPO']:
                ref=metric(z,k)
                for name in (['Brier'] if k=='TEMPO' else best):
                    u[m,name+'_'+k]=ref[name]-best[name]
            u[m,'MSE_mean']=(z.lost-z.lost_mean)**2-best['MSE']
            for k in modes[:5]:
                loss=metric(z,k)['Brier'].mean()
                for shift in range(1,len(z)):
                    pm=np.roll(z[k],shift)
                    rotation.append(dict(market=m,model=k,shift=shift,observed=loss,brier=np.mean((z.reset-pm)**2),
                        at_least=np.mean((z.reset-pm)**2)<=loss+1e-12))
        sample={'full':z,'since2024':z.loc['2024-01':]}
        sample.update({str(i):z[z.index.str[:4]==str(i)] for i in range(2022,2027)})
        for key,x in sample.items():
            n=len(x);y=x.reset
            for k in modes:
                scores=metric(x,k)
                tab.append(dict(market=m,sample=key,model=k,n=n,changes=y.sum(),prob=x[k].mean(),auc=auc(y,x[k]),
                    brier=scores['Brier'].mean(),logloss=scores['Log'].mean(),lost=x.lost.mean(),predicted_loss=x['lost_'+k].mean(),
                    mse=scores['MSE'].mean(),rmse21=21*np.sqrt(scores['MSE'].mean()),mae21=21*(x.lost-x['lost_'+k]).abs().mean(),
                    mean_mse=((x.lost-x.lost_mean)**2).mean(),days_mean=x.days.mean(),full_days_mean=x.full_days.mean()))
            v=x.alarm;tp=int(y[v].sum());fp=int(v.sum()-tp);fn=int(y.sum()-tp);tn=n-tp-fp-fn
            alarms.append(dict(market=m,sample=key,n=n,tp=tp,fp=fp,fn=fn,tn=tn,precision=tp/(tp+fp) if tp+fp else np.nan,
                recall=tp/(tp+fn) if tp+fn else np.nan,alarms=v.sum(),lost_alarm=x.lost[v].mean(),lost_normal=x.lost[~v].mean(),
                held_alarm=x.days[v].mean(),held_normal=x.days[~v].mean()))
        for k,r in z.groupby(pd.cut(z.PIANO,[-1,.1,.2,.3,.4,.5,1]),observed=True):
            ranges.append(dict(market=m,upper=k.right,n=len(r),expected=r.PIANO.mean(),observed=r.reset.mean(),changes=r.reset.sum(),mean_days=r.days.mean()))
        for k in ['NETTO','FILTRO','BREVE','FUTURO','avoided']:
            a=z[z[k]]
            active.append(dict(market=m,rule=k,n=len(a),changes=a.reset.sum(),favourable=(a.B75>1.e-9).sum(),benefit=a.B75.mean(),
               benefit_end=a.gain_end.mean(),total=a.B75.sum(),after=a.gain_end.sum()))
    for v,n in [(tab,'metrics'),(rotation,'rotations'),(alarms,'alarms'),(ranges,'bins'),(active,'actions')]:save(v,n)
    return bands(u,'prediction')
def economics(data):
    accounts=get('accounts').query('year==2022')
    monthly=get('monthly').query('scenario=="base" and month>="2022-01"')
    v={};contrasts=[];contrib=[]
    for m,z in data.items():
        a=accounts.query('market==@m').set_index(['scenario','rule'])
        t=monthly.query('market==@m').pivot(index='month',columns='rule',values='logret')
        q=monthly.query('market==@m').pivot(index='month',columns='rule',values='plan')
        assert t.index.equals(z.index) and q.index.equals(t.index)
        for k in t:
            y=a.loc['base',k]
            assert abs(np.expm1(t[k].sum()/y.elapsed)-y.cagr)<1.e-11
        for k in ['E14','UNICA','NETTO']:
            log=100*(t.FILTRO-t[k])*58/y.elapsed
            v[m,k]=log
            r=a.xs('FILTRO',level='rule');s=a.xs(k,level='rule')
            e=100*(r.cagr-s.cagr);dd=100*(r.mdd-s.mdd)
            contrasts.append(dict(market=m,control=k,base=e.base,cost=e.cost,lag=e.lag,joint=e.joint,
                        dd_gain=dd.base,worst_dd_gain=dd.min(),log_pa=log.mean(),no1=log.nsmallest(57).mean(),
                        no3=log.nsmallest(55).mean()))
            for mo,value in log.items():
                contrib.append(dict(market=m,month=mo,control=k,calendar_log_pa_pp=value/58,
                     plan_log_pa_pp=100*(q.loc[mo,'FILTRO']-q.loc[mo,k])/y.elapsed,
                     veto=z.loc[mo,'avoided'],plan_diff_pp=100*(np.expm1(q.loc[mo,'FILTRO'])-np.expm1(q.loc[mo,k]))))
    save(contrasts,'contrasts');save(contrib,'contributions')
    return bands(v,'account')
def checks(data):
    exact=get('exact').set_index('market');results=[]
    for m,z in data.items():
        t=get('intervals').query('market==@m and family=="prediction"')
        a=get('contrasts').query('market==@m')
        pred=t[t.control.str.endswith(('_STORIA','_RECENTE'))]
        exact_case=m in exact.index and exact.loc[m,'n']>1
        g=dict(market=m,changes=z.reset.sum(),veto=z.avoided.sum(),DETECT=z.reset.nunique()>1,
          PRED=len(pred)==18 and pred.lower.min()>0,DISCORD=z.avoided.sum()>=5,
          GROWTH=a.base.min()>=.5,STRESS=a[['cost','lag','joint']].min().min()>=-1.e-10,
          RISK=a.worst_dd_gain.min()>=-1.,NO3=a.no3.min()>1e-10,
          EXACT=exact_case and exact.loc[m,'tail']<=.05)
        results.append(dict(**g,pass_all=all(list(g.values())[3:])))
    save(results,'gates')
def future():
    r=[dict(month=str(i),market=m) for i in pd.period_range('2027-01','2028-12',freq='M') for m in M]
    save([dict(**key,status='PLANNED',data_sha256='',model_commit='',known_utc='',registered_utc='',first_open='',
        A='',B='',STORIA='',RECENTE='',PIANO='',lost_PIANO='',NETTO='',FILTRO='',forecast_sha256='') for key in r],'future')
    save([dict(**key,forecast_sha256='',event_date='',next_plan='',event_kind='',lost='',net_NAV='',filter_NAV='',
        E14_NAV='',UNICA_NAV='',matured_utc='',obs_sha256='') for key in r],'future_results')
if __name__=='__main__':
    d=values()
    save(compute(d)+economics(d),'intervals')
    checks(d);future()
    print(get('metrics').query('market=="TR" and sample=="full"')[['model','prob','brier','logloss','auc','mse','rmse21','mae21']].round(5).to_string(index=False))
    print(get('contrasts').query('market=="TR"').round(3).to_string(index=False))
    print(get('gates').to_string(index=False))
