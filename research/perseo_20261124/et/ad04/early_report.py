"""Evaluate the fixed fifth-opening rule, explicitly separating unavoidable breaches."""
from base04 import *
from evaluate import bands,NY
from sklearn.metrics import roc_auc_score
def masked_bands(items):
    a=np.column_stack(list(items.values()))
    assert a.shape==(58,9)
    for k in [6,3,12]:
        start=np.random.default_rng(41612+k).integers(58,size=(12000,(58+k-1)//k))
        ix=((start[:,:,None]+np.arange(k))%58).reshape(12000,-1)[:,:58]
        b=np.nanmean(a[ix],axis=1);assert np.isfinite(b).all()
        mu=np.nanmean(a,axis=0);sd=b.std(0,ddof=1);ok=sd>1e-13
        critical=np.quantile((abs(b[:,ok]-mu[ok])/sd[ok]).max(1),.95)
        for j,(m,vs) in enumerate(items):
            h=sd[j]*critical if ok[j] else np.nan
            yield dict(family='Brier5',market=m,vs=vs,k=k,estimate=mu[j],lo=mu[j]-h,hi=mu[j]+h,
                        critical=critical,variable=ok[j],count=ok.sum())
def main():
    a=get('early_forecasts')
    z=get('joined')[['month','market','date','fav','other','Solo_first','Solo_return','Solo_depth','E14_return','E14_depth','event']]
    a=a.merge(z,on=['month','date','market'],validate='one_to_one').merge(get('early_episodes'),on=['month','market'],validate='one_to_one')
    assert len(a)==174 and (a.eligible==((a.Solo_first>4)|(a.Solo_first<0))).all()
    assert (a.observed_depth<=a.Solo_depth+1e-10).all()
    a['avoidable_window']=a.Solo_first>5
    a['recovery']=a.event&(a.Solo_return>=-.05)
    a['status']=np.select([~a.eligible,~a.usable,a.Solo_first==5,a.avoidable_window],
               ['early','unavailable','at_action','later'],default='no_breach')
    save(a,'early_joined')
    ac=pd.concat([get('early_accounts'),get('accounts')]).query('year==2022')
    mo=pd.concat([get('early_months'),get('months')]).query('month>="2022-01"')
    pred={};perf={};scores=[];attrib=[];years=[];stress=[];omit=[];overview=[];gates=[]
    for m in M:
        x=a[a.market==m].sort_values('month').reset_index(drop=True)
        assert list(x.month)==list(MONTH[24:])
        v=x[x.usable];n=len(v);k=int(v.event.sum())
        overview.append(dict(market=m,n=58,breaches=x.event.sum(),already=(~x.eligible).sum(),
          unavailable=(x.eligible&~x.usable).sum(),at_action=(v.Solo_first==5).sum(),
          later=v.avoidable_window.sum(),evaluated=n,residual=k,live_alerts=x.Live.sum(),
          hits=(v.Live&v.event).sum(),hits_later=(v.Live&v.avoidable_window).sum(),
          changed=(x.Live&x.account_changed).sum(),recovered=(v.Live&v.recovery).sum()))
        for name in ['Live','Start','Freq','Distance','Half']:
            flag=v[name];hit=v.event&flag;h=hit.sum()
            obs=dict(market=m,rule=name,n=n,k=k,alerts=flag.sum(),hits=h,
                later_hits=(hit&v.avoidable_window).sum(),missed=k-h,false_positive=flag.sum()-h,
                precision=h/flag.sum() if flag.any() else np.nan,recall=h/k,recall_full=h/x.event.sum(),
                close_loss=(v.Solo_return<-.05).sum(),detected_close_loss=((v.Solo_return<-.05)&flag).sum(),
                mean_delta=v.loc[flag,'delta'].mean(),mean_floor=v.loc[flag,'floor'].mean())
            if name!='Half':
                p=v[name+'_p'];obs.update(brier=np.mean((p-v.event)**2),auc=roc_auc_score(v.event,p),
                     actual=v.event.mean(),predicted=p.mean())
                if name!='Live':
                    pred[m,name]=(x[name+'_p']-x.event)**2-(x.Live_p-x.event)**2
            scores.append(obs)
            for tag,mask in [('hit',hit),('FP',flag&~v.event),('FN',~flag&v.event),
                    ('late',flag&(v.Solo_first==5)),('later_hit',flag&v.avoidable_window)]:
                q=v[mask]
                attrib.append(dict(market=m,rule=name,group=tag,n=len(q),sum_delta=q.delta.sum(),
                  mean_delta=q.delta.mean(),mean_floor=q.floor.mean(),positive=(q.delta>1e-12).sum(),
                  negative=(q.delta< -1e-12).sum(),active=q.account_changed.sum()))
        ledger=mo[mo.market==m].pivot(index='month',columns='rule',values='logret')
        q=ac[ac.market==m].pivot(index='scenario',columns='rule',values='cagr')
        dd=ac[ac.market==m].pivot(index='scenario',columns='rule',values='mdd')
        for r in ['E14','Half']:
            perf[m,r]=(ledger.Live-ledger[r]).to_numpy()*58/NY
            assert abs(perf[m,r].mean()-np.log((1+q.loc['base','Live'])/(1+q.loc['base',r])))<1e-10
        for sc in q.index:
            stress.append(dict(market=m,scenario=sc,dcagr=q.loc[sc,'Live']-q.loc[sc,'E14'],
                         dmdd=dd.loc[sc,'Live']-dd.loc[sc,'E14']))
        d=ledger.Live-ledger.E14
        for kdrop in [0,1,3]:
            exc=d.nlargest(kdrop).index
            omit.append(dict(market=m,metric='growth',omit=kdrop,removed='|'.join(exc),
                               remaining=12*d.drop(exc).mean()))
            for r in ['Start','Freq','Distance']:
                b=pred[m,r].dropna();exc=b.nlargest(kdrop).index
                omit.append(dict(market=m,metric='Brier_vs_'+r,omit=kdrop,removed='|'.join(x.loc[exc,'month']),
                                remaining=b.drop(exc).mean()))
        for y in range(2022,2027):
            ix=x.month.str.startswith(str(y));g=x[ix&x.usable]
            years.append(dict(market=m,year=y,n=len(g),events=g.event.sum(),alerts=g.Live.sum(),hits=(g.event&g.Live).sum(),
                 brier_adv_start=pred[m,'Start'][ix].mean(),brier_adv_distance=pred[m,'Distance'][ix].mean(),
                 ret=np.expm1(ledger.Live[ix.values].sum()),ref=np.expm1(ledger.E14[ix.values].sum())))
    ci=pd.DataFrame(list(masked_bands(pred))+list(bands('Live',perf)))
    for m in M:
        s=pd.DataFrame(scores).query('market==@m and rule=="Live"').iloc[0]
        t=pd.DataFrame(stress).query('market==@m').set_index('scenario')
        b=ci.query('market==@m and family=="Brier5" and k==6')
        gates.append(dict(market=m,brier_lower_all=b.lo.min()>0,alerts=s.alerts>=10,recall=s.recall>=.5,
            cagr=t.loc['base','dcagr']>=-.005,drawdown=t.loc['base','dmdd']>=.01,stress=t.drop('base').dcagr.min()>=-.01,
            omit3=pd.DataFrame(omit).query('market==@m and metric=="growth" and omit==3').remaining.iloc[0]>=-.005))
    for f,rows in [('scores',scores),('attribution',attrib),('years',years),('stress',stress),('omit',omit),
                   ('overview',overview),('gates',gates),('intervals',ci)]:save(rows,'early_'+f)
    print('AD04C all gates passed?',pd.DataFrame(gates).set_index('market').all(axis=1).to_dict())
if __name__=='__main__':main()
