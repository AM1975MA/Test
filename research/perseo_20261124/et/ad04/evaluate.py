"""Evaluate without selecting thresholds. Every row of a block draw is shared across markets."""
from base04 import *
from scipy.stats import hypergeom
from sklearn.metrics import roc_auc_score,average_precision_score
MOD=['Risk','Vol','Freq'];RULES=MOD+['Rel','RelVol']
NY=(pd.Timestamp('2026-11-02')-pd.Timestamp('2022-01-03')).days/365.2425
def avg(x):return np.mean(x) if len(x) else np.nan
def diff(x,y):return avg(x)-avg(y)
def bands(family,items):
    x=np.column_stack(list(items.values()))
    assert x.shape==(58,6) and np.isfinite(x).all()
    for k in [6,3,12]:
        start=np.random.default_rng(41612+k).integers(58,size=(12000,(58+k-1)//k))
        ix=((start[:,:,None]+np.arange(k))%58).reshape(12000,-1)[:,:58]
        b=x[ix].mean(1)
        mu=x.mean(0);sd=b.std(0,ddof=1);ok=sd>1e-13
        critical=np.quantile((abs(b[:,ok]-mu[ok])/sd[ok]).max(1),.95) if ok.any() else np.nan
        for j,(m,vs) in enumerate(items):
            h=sd[j]*critical if ok[j] else np.nan
            yield dict(family=family,market=m,vs=vs,k=k,estimate=mu[j],lo=mu[j]-h,hi=mu[j]+h,
                        critical=critical,variable=ok[j],count=ok.sum())
def merge():
    f=get('forecasts').merge(get('relative'),on=['market','date','month'],validate='one_to_one')
    a=f.merge(get('episodes'),on=['market','date','month','fav','other'],validate='one_to_one')
    assert len(a)==174 and (a.last_maturity<a.month+'-01').all()
    a['event']=a.Solo_depth>.05
    a['excess']=(a.Solo_depth-.05).clip(lower=0.)
    a['outcome']=np.select([a.event&a.Risk,a.Risk, a.event],['TP','FP','FN'],default='TN')
    a['rel_outcome']=np.select([a.event&a.Rel,a.Rel, a.event],['TP','FP','FN'],default='TN')
    a['delta']=a.Cut_return-a.E14_return
    a['floor_gain']=a.E14_depth-a.Cut_depth
    a['parity_delta']=a.Pari_return-a.E14_return
    a['parity_floor_gain']=a.E14_depth-a.Pari_depth
    return a
def metrics(a,m):
    scores=[]
    for label,valid,y in [('Solo',np.ones(len(a),bool),a.event),('ETF',a.raw_depth.notna(),a.raw_depth>.05),
                          ('E14',np.ones(len(a),bool),a.E14_depth>.05)]:
        for name in MOD:
            p=a[name+'_p'][valid].to_numpy();t=y[valid].to_numpy(float)
            z=dict(market=m,target=label,model=name,n=len(t),events=int(t.sum()),avg_prob=p.mean(),actual=t.mean(),
                   brier=np.mean((p-t)**2),auc=roc_auc_score(t,p) if t.max()!=t.min() else np.nan,
                   ap=average_precision_score(t,p) if t.sum()>0 else np.nan)
            if label=='Solo':
                z.update(mse=np.mean((a[name+'_d']-a.Solo_depth)**2),mae=np.mean(abs(a[name+'_d']-a.Solo_depth)),
                        estimated_depth=a[name+'_d'].mean(),actual_depth=a.Solo_depth.mean(),
                        mse_excess=np.mean((a[name+'_e']-a.excess)**2))
            scores.append(z)
    return scores
def alarms(a,m,r,flag):
    T=a.event.to_numpy();d=a.Solo_depth.to_numpy();z=T&flag
    n=int(flag.sum());k=int(T.sum());hit=int(z.sum())
    pr=avg(T[flag]);rate=avg(T[~flag])
    return dict(market=m,rule=r,n=len(a),events=k,alarms=n,tp=hit,fp=n-hit,fn=k-hit,tn=len(a)-n-k+hit,
          precision=pr,recall=hit/k,without=rate,lift_pp=100*(pr-rate),avg_depth=avg(d[flag]),
          avg_no_depth=avg(d[~flag]),severity_share=d[flag].sum()/d.sum(),cost_class=(n-hit)+2*(k-hit),
          hypergeom_tail=hypergeom.sf(hit-1,len(a),k,n) if 0<n<len(a) else np.nan,
          avg_delta_all=(a.delta*flag).mean(),avg_floor_all=(a.floor_gain*flag).mean(),
          avg_delta_flag=avg(a.delta.to_numpy()[flag]),avg_floor_flag=avg(a.floor_gain.to_numpy()[flag]))
def main():
    f=merge();save(f,'joined')
    ac=get('accounts').query('year==2022')
    rot=get('rotations')
    mo=get('months').query('month>="2022-01"')
    scores=[];summary=[];attrib=[];gains=[];omit=[];rnd=[];years=[];cal=[];raw=[];stress=[];discord=[]
    fam={k:{} for k in ['Brier','Depth','Risk','Rel']}
    for im,m in enumerate(M):
        a=f[f.market==m].sort_values('month').reset_index(drop=True)
        assert list(a.month)==list(MONTH[24:])
        t=a.event.to_numpy(float);d=a.Solo_depth.to_numpy()
        scores+=metrics(a,m)
        raw.append(dict(market=m,n=58,events=int(t.sum()),end_loss=(a.Solo_return<-.05).sum(),
            e14_events=(a.E14_depth>.05).sum(),e14_end_loss=(a.E14_return<-.05).sum(),recovered=(a.event&(a.Solo_return>=-.05)).sum(),
            e14_hits=(a.event&(a.E14_depth>.05)).sum(),role_changes=(a.role_changes>0).sum(),raw_complete=a.raw_depth.notna().sum(),
            raw_events=(a.raw_depth>.05).sum(),raw_both=(a.event&(a.raw_depth>.05)).sum(),avg_first=a.Solo_first[a.event].mean()))
        for vs in ['Vol','Freq']:
            fam['Brier'][m,vs]=(a[vs+'_p']-t)**2-(a.Risk_p-t)**2
            fam['Depth'][m,vs]=(a[vs+'_d']-d)**2-(a.Risk_d-d)**2
        for r in MOD:
            for lo,hi in [(0,.2),(.2,1/3),(1/3,.5),(.5,1.00001)]:
                ok=(a[r+'_p']>=lo)&(a[r+'_p']<hi)
                cal.append(dict(market=m,rule=r,lower=lo,upper=min(hi,1),n=ok.sum(),
                    forecast=a[r+'_p'][ok].mean(),observed=a.event[ok].mean()))
        for r in RULES:
            flag=a[r].to_numpy(bool);summary.append(alarms(a,m,r,flag))
            for state,mask in [('TP',flag&a.event),('FP',flag&~a.event),('FN',~flag&a.event),('TN',~flag&~a.event)]:
                h=a[mask]
                for policy,j,k in [('Cut','delta','floor_gain'),('Pari','parity_delta','parity_floor_gain')]:
                    attrib.append(dict(market=m,rule=r,state=state,policy=policy,n=len(h),
                            mean_delta=h[j].mean(),mean_floor=h[k].mean(),sum_delta=h[j].sum(),sum_floor=h[k].sum(),
                            n_positive=(h[j]>1.e-12).sum(),n_negative=(h[j]<-1.e-12).sum(),solo_depth=h.Solo_depth.mean(),
                            e14_depth=h.E14_depth.mean(),end_loss=(h.Solo_return<-.05).sum()))
        q=ac[ac.market==m].pivot(index='scenario',columns='rule',values='cagr')
        dd=ac[ac.market==m].pivot(index='scenario',columns='rule',values='mdd')
        v=mo[mo.market==m].pivot(index='month',columns='rule',values='logret')
        assert list(v.index)==list(MONTH[24:])
        for r,ctrl,se in [('Risk','Vol',1000),('Rel','RelVol',2000)]:
            flag=a[r].to_numpy(bool);n=flag.sum();other=a[ctrl].to_numpy(bool)
            discord.append(dict(market=m,rule=r,control=ctrl,added=(flag&~other).sum(),lost=(other&~flag).sum(),
                     new_hits=t[flag&~other].sum(),missed_vs_control=t[other&~flag].sum(),both_alert=(flag&other).sum()))
            matched=np.zeros(58,bool)
            matched[np.argsort(-a.Vol_p.to_numpy(),kind='stable')[:n]]=True
            summary.append(alarms(a,m,'MatchedVol_'+r,matched))
            g=np.random.default_rng([41612,im,se]);mask=np.zeros((1000,58),bool)
            mask[np.arange(1000)[:,None],np.argsort(g.random((1000,58)),axis=1)[:,:n]]=True
            for metric,y in [('hits',t),('depth',d),('return',a.delta.to_numpy()),('floor',a.floor_gain.to_numpy())]:
                points=mask@y;val=flag@y
                rnd.append(dict(market=m,rule=r,metric=metric,actual=val,mean=points.mean(),median=np.median(points),
                    at_least=(points>=val-1e-12).sum(),n=1000,informative=0<n<58,q025=np.quantile(points,.025),q975=np.quantile(points,.975)))
            for vs in ['E14',ctrl]:
                delta=v[r]-v[vs];fm=delta.to_numpy()*58/NY
                assert abs(fm.mean()-np.log((1+q.loc['base',r])/(1+q.loc['base',vs])))<1e-10
                fam[r][m,vs]=fm
            for sc in q.index:
                stress.append(dict(market=m,rule=r,scenario=sc,dcagr=q.loc[sc,r]-q.loc[sc,'E14'],
                      dmdd=dd.loc[sc,r]-dd.loc[sc,'E14']))
            delta=v[r]-v.E14
            rolling=rot[(rot.market==m)&(rot.rule==r)]
            origin=rolling.loc[rolling['shift']==0,'cagr'].iloc[0]
            assert abs(origin-q.loc['base',r])<1e-10
            for k in [0,1,3]:
                rem=delta.nlargest(k).index
                gains.append(dict(market=m,rule=r,k=k,omitted='|'.join(rem) if 0<n<58 else '',
                         annual_log=12*delta.drop(rem).mean(),rotations_at_least=((rolling['shift']>0)&(rolling.cagr>=origin-1.e-12)).sum(),
                         distinct_schedules=len({tuple(np.roll(flag,j)) for j in range(58)})))
            for fav in sorted(a.fav.unique()):
                excl=a.fav.eq(fav).to_numpy()
                z=flag*(np.log1p(a.Cut_return)-np.log1p(a.E14_return))
                omit.append(dict(market=m,rule=r,favorite=fav,n=excl.sum(),alarms=flag[excl].sum(),
                    contribution=z[excl].sum(),remaining=z[~excl].sum(),brier_adv_vol_rest=np.asarray(fam['Brier'][m,'Vol'])[~excl].mean()))
            for y in range(2022,2027):
                ix=a.month.str.startswith(str(y)).to_numpy()
                years.append(dict(market=m,rule=r,year=y,n=ix.sum(),alerts=flag[ix].sum(),events=t[ix].sum(),
                      hits=t[ix&flag].sum(),ret=np.expm1(v.loc[ix,r].sum()),e14=np.expm1(v.E14[ix].sum()),
                      brier_adv_vol=np.asarray(fam['Brier'][m,'Vol'])[ix].mean()))
    ci=pd.DataFrame([b for family,ls in fam.items() for b in bands(family,ls)])
    out=pd.DataFrame(summary)
    gates=[]
    for m in M:
        def add(model,test,val,req,passed):
            gates.append(dict(market=m,model=model,criterion=test,value=val,requirement=req,
                           passed=bool(passed) if np.isfinite(val) else False))
        for model in ['Risk','Rel']:
            hh=out[out.market.eq(m)].set_index('rule')
            row=hh.loc[model]
            add(model,'alerts',row.alarms,'>=10',row.alarms>=10)
            add(model,'nonalerts',58-row.alarms,'>=10',58-row.alarms>=10)
            add(model,'recall',row.recall,'>=0.5',row.recall>=.5)
            if model=='Risk':
                for vs in ['Vol','Freq']:
                    for family,field in [('Brier','lo'),('Depth','estimate')]:
                        z=ci.query('market==@m and family==@family and k==6 and vs==@vs').iloc[0][field]
                        add(model,family+'_'+vs,z,'>0' if field=='lo' else '>=0',z>0 if field=='lo' else z>=0)
            else:
                z=row.lift_pp-hh.loc['RelVol','lift_pp']
                add(model,'lift',row.lift_pp,'>0',row.lift_pp>0)
                add(model,'lift_adv_vol',z,'>0',z>0)
            st=pd.DataFrame(stress).query('rule==@model and market==@m').set_index('scenario')
            for k,j in [('dcagr',-.005),('dmdd',.01)]:
                z=st.loc['base',k];add(model,k,z,'>='+str(j),z>=j)
            z=st.drop('base').dcagr.min();add(model,'stress',z,'>=-0.01',z>=-.01)
            z=pd.DataFrame(gains).query('market==@m and rule==@model and k==3').annual_log.iloc[0]
            add(model,'omit3',z,'>=-0.005',z>=-.005)
    for name,obj in [('skill',scores),('alerts',summary),('attribution',attrib),('robustness',gains),
        ('omit',omit),('random',rnd),('years',years),('calibration',cal),('exposures',raw),('stress',stress),
        ('discordance',discord),('intervals',ci),('gates',gates)]:save(obj,name)
    print('All gates passed?',pd.DataFrame(gates).groupby(['market','model']).passed.all().to_dict())
if __name__=='__main__':main()
