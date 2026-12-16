"""Evaluate the frozen forecasts and the subsequent continuous accounts separately."""
from base import *
from itertools import product

def bands(family,v):
    a=np.stack(list(v.values()),axis=1)
    assert a.shape==(58,len(v)) and np.isfinite(a).all()
    point=a.mean(0)
    ans=[]
    for b in [3,6,12]:
        idx=blocks(np.random.default_rng(731216+b),58,b,12000)
        res=a[idx].mean(1)
        se=res.std(0,ddof=1)
        mask=se>1.e-12
        z=np.abs((res-point)[:,mask]/se[mask])
        crit=np.quantile(z.max(1),.95)
        for j,(m,k) in enumerate(v):
            d=crit*se[j] if mask[j] else 0
            ans.append(dict(family=family,market=m,contrast=k,block=b,n=58,estimate=point[j],
                    lo=point[j]-d,hi=point[j]+d,se=se[j],critical=crit,constant=not mask[j],
                    without_top3=np.sort(a[:,j])[:-3].mean()))
    return ans

def prediction():
    p=get('forecast').merge(get('segments'),on=K,validate='one_to_one').sort_values(['market','mi'])
    assert len(p)==174
    p['discord']=p.NETTO!=p.DUE
    save(p,'detail')
    save(p[p.NETTO|p.DUE],'active')
    rows=[];series={};hist=[];omit=[]
    for m in M:
        a=p.query("market==@m").reset_index(drop=True)
        assert np.array_equal(a.mi,np.arange(24,82))
        q=lambda s:a[s].values
        for tag,k,y,pred in [('total_netto','total',q('direct'),'gain'),('total_zero','total',0,'gain'),
            ('first_zero','first',0,'early'),('rest_zero','rest',0,'late')]:
            val=(q(k)-y)**2-(q(k)-q(pred))**2
            series[m,tag]=val
            for i,r in a.iterrows():
                omit.append(dict(market=m,contrast=tag,month=r.month,delta_mse=val[i],mean_without=np.delete(val,i).mean()))
        windows=[('full',a),('since24',a[a.mi>=48]),('reset',a[a.reset]),('stable',a[~a.reset]),
                 ('DUE',a[a.DUE]),('NETTO',a[a.NETTO]),('different',a[a.discord])]
        windows.extend((yy,a[a.month.str.startswith(yy)]) for yy in map(str,range(2022,2027)))
        for tag,h in windows:
            if len(h)==0:continue
            hist.append(dict(market=m,sample=tag,n=len(h),DUE=h.DUE.sum(),NETTO=h.NETTO.sum(),
                disagreed=h.discord.sum(),reset=h.reset.sum(),positive=(h.total>1e-9).sum(),wins_first=(h['first']>1e-9).sum(),
                wins_rest=(h.rest>1.e-9).sum(),first_mean=h['first'].mean(),rest_mean=h.rest.mean(),total_mean=h.total.mean(),
                first_sum=h['first'].sum(),rest_sum=h.rest.sum(),total_sum=h.total.sum(),after_sum=h.after.sum(),
                early_hat=h.early.mean(),late_hat=h.late.mean(),gain_hat=h.gain.mean(),
                p_brier=((h.p-old.score(h.total))**2).mean()))
            for k,pr,loc,portion in [('first','early','local_early',5/21),('rest','late','local_late',16/21),('total','gain','local',1)]:
                ref={'DUE':h[pr],'ZERO':np.zeros(len(h)),'LOCAL':h[loc],'NETTO' if k=='total' else 'PRO_RATA':h.direct*portion}
                if k!='first':ref['UNSCALED']=h.uncut if k=='total' else h.conditional
                y=h[k].values
                valid=abs(y)>1.e-9
                for rule,x in ref.items():
                    x=np.asarray(x)
                    err=y-x
                    rows.append(dict(market=m,sample=tag,segment=k,rule=rule,n=len(h),
                        sign_n=valid.sum(),sign_correct=((x*y>0)&valid).sum(),mean=y.mean(),forecast=x.mean(),
                        bias=-err.mean(),mae=abs(err).mean(),mse=(err**2).mean(),rmse=np.sqrt((err**2).mean())))
    save(rows,'accuracy')
    save(hist,'episodes')
    save(omit,'prediction_omissions')
    return bands('forecast',series)

def economic():
    a=get('accounts').query('year==2022')
    q=get('monthly').query('month>="2022-01"')
    contrasts=[];omit=[];v={};checks=[]
    for m in M:
        ref=get('forecast').query('market==@m')
        for sc in ['base','cost','lag','joint']:
            h=a.query('market==@m and scenario==@sc').set_index('rule')
            by=q.query('market==@m and scenario==@sc').pivot(index='month',columns='rule',values='logret')
            np.testing.assert_allclose(np.expm1(by.sum()/h.elapsed),h.cagr.reindex(by.columns),atol=1.e-12,rtol=0.)
            for control in ['NETTO','E14','UNICA','PARI']:
                delta=(by.DUE-by[control]).values
                if sc=='base' and control!='PARI':v[m,control]=1200*delta
                row=h.loc['DUE']
                base=h.loc[control]
                for i,month in enumerate(by.index):
                    omit.append(dict(market=m,scenario=sc,control=control,month=month,log_pp=100*delta[i],
                          log_pa_omit=1200*np.delete(delta,i).mean(),
                          delta_cagr_neutralized=100*(np.exp((by.DUE.sum()-delta[i])/row.elapsed)-1-base.cagr)))
                order=np.argsort(-delta,kind='stable')
                contrasts.append(dict(market=m,scenario=sc,control=control,
                    cagr_pp=100*(row.cagr-base.cagr),dd_worse_pp=100*(base.mdd-row.mdd),
                    log_pa=1200*delta.mean(),without_top=1200*delta[order[1:]].mean(),
                    without_top3=1200*delta[order[3:]].mean(),months_removed='|'.join(by.index[order[:3]]) if np.any(delta) else '',
                    orders=row.orders-base.orders,fees=row.fees-base.fees))
    save(omit,'omissions')
    save(contrasts,'contrasts')
    return bands('account',v)
def matrix(intervals):
    c=get('contrasts')
    z=get('random')
    p=get('forecast')
    rows=[]
    for m in M:
        a=p[p.market==m]
        add=lambda item,metric,test,ok:rows.append(dict(market=m,criterion=item,value=metric,threshold=test,passed=ok))
        d=(a.DUE!=a.NETTO).sum()
        add('disagreement',d,'>=5',d>=5)
        for name in ['total_zero','total_netto']:
            lb=intervals.query('market==@m and contrast==@name and block==6').lo.item()
            add('lo_'+name,lb,'>0',lb>0)
        for rule in ['NETTO','E14','UNICA']:
            r=c.query('market==@m and control==@rule')
            for item,metric,target,ok in [('cagr',r[r.scenario=='base'].cagr_pp.item(),'>=0.50',lambda x:x>=.5),
                ('stress',r[r.scenario!='base'].cagr_pp.min(),'>=0',lambda x:x>=0),
                ('mdd',r.dd_worse_pp.max(),'<=1',lambda x:x<=1),
                ('without_top3',r[r.scenario=='base'].without_top3.item(),'>0',lambda x:x>0)]:
                add(item+'_'+rule,metric,target,ok(metric))
        tail=z.query('market==@m and rule=="DUE"')['tail']
        if len(tail):add('random',tail.item(),'<=0.05',tail.item()<=.05)
        else:add('random',np.nan,'degenerate',None)
    save(rows,'checks')
if __name__=='__main__':
    intervals=pd.DataFrame(prediction()+economic())
    save(intervals,'intervals')
    matrix(intervals)
    print(intervals.query('block==6')[['market','contrast','estimate','lo','hi','without_top3']].round(5).to_string(index=False))
