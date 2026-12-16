"""ET77–78. Fit no forecasts here. Use signed contributions, synchronized month blocks."""
from shared76 import *
from scipy.stats import spearmanr
def intervals(series,family):
    x=np.array(list(series.values())).T
    assert x.shape==(58,18) and np.isfinite(x).all()
    point=x.mean(0)
    out=[]
    for b in [6,3,12]:
        idx=blocks(np.random.default_rng(761216+b),58,b,12000)
        vals=x[idx].mean(1)
        std=vals.std(0,ddof=1)
        ok=std>1e-12
        crit=np.quantile(np.max(np.abs((vals[:,ok]-point[ok])/std[ok]),axis=1),.95)
        for i,(m,r,t) in enumerate(series):
            a=point[i]
            w=crit*std[i] if ok[i] else 0
            out.append(dict(family=family,market=m,rule=r,control=t,block=b,n=58,estimate=a,lo=a-w,hi=a+w,
                critical=crit,se=std[i],degenerate=not ok[i],without_best=np.sort(x[:,i])[:-1].mean(),
                without_top3=np.sort(x[:,i])[:-3].mean()))
    return out

def isolated():
    z=rd('choices').merge(rd('segments',73),on=K,validate='one_to_one').sort_values(['market','mi'])
    assert len(z)==174 and z.total.notna().all()
    z['sign_diff']=z.MARGINE!=z.N_MARGINE
    z['p_diff']=z.DOPPIO!=z.N_DOPPIO
    z['decision_diff']=z.DUE!=z.NETTO
    z['correct']=np.where(z.MARGINE,old.score(z.total),1-old.score(z.total))
    z['correct_n']=np.where(z.N_MARGINE,old.score(z.total),1-old.score(z.total))
    z['diff_value']=(z.MARGINE.astype(int)-z.N_MARGINE.astype(int))*z.total
    z['diff_final']=(z.DUE.astype(int)-z.NETTO.astype(int))*z.total
    z['missing']=z.DOPPIO&~z.DUE
    z['lost_to_p']=z.MARGINE&~z.DOPPIO
    z['accepted']=z.DUE
    cols=['market','month','A','B','direct','gain','p','joint_direct','joint','p_votes','d_votes']+N+D+['sign_diff','p_diff','decision_diff','d_veto','days','first','rest','total','correct','diff_value','diff_final']
    save(z,'detail')
    save(z.loc[z.sign_diff|z.decision_diff,cols],'discord')
    groups=[];tab=[];details=[];series={};scores=[]
    for m in M:
        a=z[z.market==m].reset_index(drop=True)
        assert np.array_equal(a.mi,np.arange(24,82))
        limits=dict(all=np.ones(58,bool),early_reset=a.reset,no_reset=~a.reset)
        limits.update({str(k):a.month.str.startswith(str(k)) for k in range(2022,2027)})
        selectors={s:a[s] for s in N+D+['missing','lost_to_p','sign_diff','p_diff','decision_diff']}
        selectors.update(all=limits['all'],added=a.sign_diff&a.DOPPIO,avoided=a.sign_diff&a.N_DOPPIO,
                         both_positive=a.DOPPIO&a.N_DOPPIO,probability_pass=a.p_ok)
        selectors.update({key:a.d_veto==key for key in ['both_fail','p_fails','gain_fails','only_joint']})
        for name,mask in selectors.items():
            for sample,period in limits.items():
                h=a[period&mask]
                groups.append(dict(market=m,group=name,sample=sample,n=len(h),up=(h.total>1e-9).sum(),flat=(abs(h.total)<=1e-9).sum(),
                    down=(h.total< -1e-9).sum(),correct=h.correct.sum(),correct_n=h.correct_n.sum(),sign_diff=h.sign_diff.sum(),
                    p_diff=h.p_diff.sum(),final_diff=h.decision_diff.sum(),DUE=h.DUE.sum(),NETTO=h.NETTO.sum(),
                    resets=h.reset.sum(),avg_first=h['first'].mean(),avg_rest=h.rest.mean(),avg=h.total.mean(),med=h.total.median(),
                    sum_pp=h.total.sum(),mean_hat=h.gain.mean(),avg_joint=h.joint.mean(),mc_changed=(h.flips9>0).sum()))
        h=a[a.DOPPIO]
        v=h.joint.values
        good=v[h.total>1e-9];bad=v[h.total< -1e-9]
        gap=good[:,None]-bad
        auc=old.score(gap).mean() if gap.size else np.nan
        scores.append(dict(market=m,n=len(v),good=len(good),bad=len(bad),pairs=gap.size,auc=auc,
            rho=spearmanr(h.joint,h.total).statistic if len(v)>1 else np.nan,
            avg_votes_up=good.mean() if len(good) else np.nan,avg_votes_down=bad.mean() if len(bad) else np.nan))
        for r,t in PAIRS:
            s=a[r].astype(int)-a[t].astype(int)
            y=(s*a.total).to_numpy()
            series[m,r,t]=y
            tab.append(dict(market=m,rule=r,control=t,n=len(a),different=(s!=0).sum(),rule_only=(s==1).sum(),control_only=(s==-1).sum(),
                win=(y>1e-9).sum(),loss=(y< -1e-9).sum(),mean=y.mean(),mean_changed=y[s!=0].mean() if (s!=0).any() else np.nan,
                avg_first=(a['first']*s).mean(),avg_rest=(a.rest*s).mean(),without_top3=np.sort(y)[:-3].mean()))
            for i,x in enumerate(y):
                details.append(dict(market=m,month=a.month[i],rule=r,control=t,move=s[i],pp=x,mean_excluding=np.delete(y,i).mean()))
    save(groups,'groups');save(tab,'isolated');save(scores,'ranking');save(details,'contribution')
    return intervals(series,'isolated_pp')
def economic():
    x=rd('accounts').query('year==2022')
    q=rd('monthly').query('month>="2022-01"')
    contrasts=[];omit=[];series={}
    for m in M:
        for sc in ['base','cost','lag','joint']:
            tab=x.query('market==@m and scenario==@sc').set_index('rule')
            by=q.query('market==@m and scenario==@sc').pivot(index='month',columns='rule',values='logret')
            np.testing.assert_allclose(np.expm1(by.sum()/tab.elapsed),tab.cagr.reindex(by.columns),atol=1.e-12,rtol=0.)
            for r,t in dict.fromkeys(PAIRS+[(r,t) for r in D[:2] for t in CTRL]):
                a=tab.loc[r];b=tab.loc[t]
                v=(by[r]-by[t]).to_numpy()
                if sc=='base' and (r,t) in PAIRS:
                    series[m,r,t]=1200*v
                    for i,month in enumerate(by.index):
                        omit.append(dict(market=m,rule=r,control=t,month=month,log_pp=100*v[i],
                              log_pa_omit=1200*np.delete(v,i).mean(),
                              delta_cagr_neutralized=100*(np.expm1((by[r].sum()-v[i])/a.elapsed)-b.cagr)))
                order=np.argsort(-v,kind='stable')
                contrasts.append(dict(market=m,scenario=sc,rule=r,control=t,cagr_pp=100*(a.cagr-b.cagr),
                    dd_worse_pp=100*(b.mdd-a.mdd),log_pa=1200*v.mean(),without_top=1200*v[order[1:]].mean(),
                    without_top3=1200*v[order[3:]].mean(),months_removed='|'.join(by.index[order[:3]]) if np.any(v) else '',
                    orders=a.orders-b.orders,fees=a.fees-b.fees))
    save(omit,'calendar');save(contrasts,'contrasts')
    return intervals(series,'log_annual_pp')
def checks(z):
    rows=[]
    for m in M:
        a=frozen(m)
        def add(kind,k,v,t,ok):rows.append(dict(market=m,family=kind,check=k,value=v,threshold=t,passed=ok))
        n=(a.DOPPIO&~a.DUE).sum()
        add('support','additional',n,'>=5',n>=5)
        for r in z.query('block==6 and market==@m and rule=="DOPPIO" and control=="DUE"').itertuples():
            add('evidence',r.family,r.lo,'>0',r.lo>0 and not r.degenerate)
        for t in ['DUE','E14']:
            h=rd('contrasts').query('market==@m and rule=="DOPPIO" and control==@t')
            for k,v,target,test in [('base',h.query('scenario=="base"').cagr_pp.item(),'>=0.50',lambda x:x>=.5),
                    ('stress',h.query('scenario!="base"').cagr_pp.min(),'>=0',lambda x:x>=0),
                    ('mdd',h.dd_worse_pp.max(),'<=1',lambda x:x<=1),
                    ('without_top3',h.query('scenario=="base"').without_top3.item(),'>0',lambda x:x>0)]:
                add('account',k+'_'+t,v,target,test(v))
        om=rd('leave_'+m)
        for num in (1,3):
            s=om[om.n==num]
            add('account','removed_'+str(num),s.delta_due_pp.min(),'>0',s.delta_due_pp.min()>0 if len(s) else None)
    save(rows,'checks')
if __name__=='__main__':
    z=pd.DataFrame(isolated()+economic())
    save(z,'intervals')
    checks(z)
    print(z.query('rule=="DOPPIO" and control=="DUE" and block==6').round(3).to_string(index=False))
