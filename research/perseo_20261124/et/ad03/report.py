"""AD03: net paired effects, predictive scores, block inference and omission diagnostics."""
from predict import *
from sklearn.metrics import roc_auc_score
def bands(family,series):
    z=np.column_stack(list(series.values()))
    assert z.shape==(58,9)
    rows=[]
    for k in [6,3,12]:
        idx=blocks(58,12000,k,31612+k)
        boot=z[idx].mean(1)
        sd=boot.std(0,ddof=1);keep=sd>1e-13
        critical=np.quantile(np.abs((boot[:,keep]-z.mean(0)[keep])/sd[keep]).max(1),.95)
        for j,(market,vs) in enumerate(series):
            mean=z[:,j].mean()
            half=sd[j]*critical if keep[j] else np.nan
            rows.append(dict(family=family,market=market,vs=vs,k=k,estimate=mean,lo=mean-half,
                hi=mean+half,critical=critical,variable=keep[j],comparisons=keep.sum()))
    return rows
def observations():
    f=get('forecasts').merge(get('labels'),on=['month','date','market'],validate='one_to_one')
    ep=get('episodes')
    f['stress']=f.solo_low<-.05
    for r in ['Solo','E14','Cassa']:
        s=ep[ep.rule==r][['market','month','logret','floor']].copy()
        s[r]=np.expm1(s.pop('logret'));s[r+'_low']=np.expm1(s.pop('floor'))
        f=f.merge(s,on=['market','month'],validate='one_to_one')
    assert len(f)==174
    np.testing.assert_allclose(f.Solo_low,f.solo_low,atol=1e-12)
    return f
def main():
    f=observations()
    ac=get('accounts').query('year==2022')
    rot=get('rotations')
    mo=get('months').query('month>="2022-01"')
    pred={};perf={};skill=[];decomp=[];omit=[];rnd=[];policy=[];rob=[];thr=[];boots=[]
    for im,m in enumerate(M):
        a=f[f.market==m].sort_values('month').reset_index(drop=True)
        assert list(a.month)==list(MONTH[24:])
        for label,models in [('win',{'Path':a.path_p,'Base':a.base_p,'Freq':a.local,'Fair':np.full(58,.5)}),
                ('cashwin',{'Path':a.path_pcash,'Base':a.base_pcash,'Freq':a.cashlocal,'Fair':np.full(58,.5)})]:
            target=a[label].values
            for name,v in models.items():
                p=np.array(v);b=(p-target)**2
                good=target!=.5
                auc=roc_auc_score(target[good],p[good])
                correct=np.where((p==.5)|(target==.5),.5,(p>.5)==(target>.5))
                skill.append(dict(market=m,label=label,model=name,n=58,ties=(~good).sum(),wins=(target==1).sum(),
                     observed=target.mean(),p=p.mean(),brier=b.mean(),auc=auc,accuracy=correct.mean()))
                if name!='Path' and label=='win':pred[m,name]=b-(a.path_p.values-target)**2
        for model,x in [('Path',a.path_delta),('Base',a.base_delta),('Freq',a.local_mean),('Zero',a.total*0)]:
            skill.append(dict(market=m,label='total',model=model,n=58,observed=a.total.mean(),p=x.mean(),
                            mse=np.mean((x-a.total)**2),mae=np.mean(np.abs(x-a.total))))
        for group,g in [('All',a),('Loss5',a[a.stress]),('Other',a[~a.stress]),('Switch',a[a.Prudente]),('Keep',a[~a.Prudente])]:
            for end in ['','_low']:
                for r,b in [('E14','Solo'),('Cassa','Solo'),('E14','Cassa')]:
                    x=g[r+end];y=g[b+end]
                    delta=x-y
                    decomp.append(dict(market=m,group=group,n=len(g),metric='floor' if end else 'end',rule=r,vs=b,
                         mean_pp=100*delta.mean(),median_pp=100*delta.median(),mean_log_bp=1e4*np.mean(np.log1p(x)-np.log1p(y)),
                         wins=(delta>1e-12).sum(),losses=(delta< -1e-12).sum(),ties=(abs(delta)<=1e-12).sum()))
        for rule in ['Prudente','Base','Diretto','Momentum']:
            action=a[rule].to_numpy(bool);act=a[action]
            diff=-a.total*action;floor=-a.floor_gain*action
            policy.append(dict(market=m,rule=rule,solo=action.sum(),correct=(act.win==0).sum(),wrong=(act.win==1).sum(),
                 ties=(act.win==.5).sum(),in_loss5=act.stress.sum(),added_log_bp=1e4*diff.mean(),
                 floor_log_bp=1e4*floor.mean(),score_log_bp=1e4*(diff+.5*floor).mean()))
        # Match the number of skipped second ETFs, not the dates or the direction of their ex-post returns.
        pick=a.Prudente.to_numpy(bool)
        rng=np.random.default_rng([31612,im,1000])
        mask=np.zeros((1000,58),bool)
        mask[np.arange(1000)[:,None],np.argsort(rng.random((1000,58)),axis=1)[:,:pick.sum()]]=True
        for name,val in [('logret',-a.total),('utility',-a.utility),('correct',1-a.win)]:
            x=(mask@val.to_numpy())/58
            obs=(pick@val.to_numpy())/58
            rnd.append(dict(market=m,metric=name,draws=1000,at_least=(x>=obs-1e-12).sum(),
                            observed=obs,median=np.median(x),q025=np.quantile(x,.025),q975=np.quantile(x,.975)))
        for key in ['fav','other']:
            for name in sorted(a[key].unique()):
                excl=a[key]==name
                z=-a.total*pick
                omit.append(dict(market=m,role=key,instrument=name,n=excl.sum(),actions=sum(excl&pick),
                          contribution_log=z[excl].sum(),remaining_log=z[~excl].sum()))
        ledger=mo[mo.market==m].pivot(index='month',columns='rule',values='logret')
        assert list(ledger.index)==list(MONTH[24:])
        acct=ac[ac.market==m].pivot(index='scenario',columns='rule',values='cagr')
        dd=ac[ac.market==m].pivot(index='scenario',columns='rule',values='mdd')
        years=(pd.Timestamp('2026-11-02')-pd.Timestamp('2022-01-03')).days/365.2425
        for r in ['E14','Solo','Base']:
            d=ledger.Prudente-ledger[r]
            perf[m,r]=d.to_numpy()*58/years
            assert abs(d.sum()/years-np.log((1+acct.loc['base','Prudente'])/(1+acct.loc['base',r])))<1e-10
        delta=ledger.Prudente-ledger.E14
        rolls=rot[rot.market==m]
        orig=rolls.query('rotation==0').cagr.iloc[0]
        assert abs(orig-acct.loc['base','Prudente'])<1e-10
        nr=(rolls.query('rotation>0').cagr>=orig-1e-12).sum()
        for k in [0,1,3]:
            exclude=delta.nlargest(k).index
            v=ledger.drop(exclude)
            rob.append(dict(market=m,k=k,excluded='|'.join(exclude),remaining_log=delta.drop(exclude).sum(),
                growth_log_pa=12*delta.drop(exclude).mean(),rotations_at_least=nr,rotations=57))
        for sc in acct.index:
            thr.append(dict(market=m,scenario=sc,dcagr=acct.loc[sc,'Prudente']-acct.loc[sc,'E14'],
               dmdd=dd.loc[sc,'Prudente']-dd.loc[sc,'E14']))
    b=pd.DataFrame(bands('Brier',pred)+bands('Growth',perf))
    save(b,'intervals')
    for rows,name in [(skill,'skill'),(decomp,'contribution'),(policy,'policy'),(omit,'omit'),(rnd,'random'),
                      (rob,'robustness'),(thr,'stress')]:save(rows,name)
    a=f.loc[f.Prudente,['market','month','date','fav','other','path_p','path_votes','E14','Solo','Cassa','E14_low','Solo_low','Cassa_low','stress']].copy()
    a['solo_minus_pair_pp']=100*(a.Solo-a.E14)
    a['floor_change_pp']=100*(a.Solo_low-a.E14_low)
    save(a,'switches')
    gates=[]
    for m in M:
        def add(test,value,threshold,ok):
            gates.append(dict(market=m,criterion=test,value=value,threshold=threshold,passed=bool(ok)))
        n=f[f.market==m].Prudente.sum()
        add('solo',n,'>=12',n>=12);add('pair',58-n,'>=12',58-n>=12)
        for r in ['Base','Freq','Fair']:
            q=b[(b.market==m)&(b.family=='Brier')&(b.vs==r)]
            v=q.estimate.iloc[0];add('Brier vs '+r,v,'>0',v>0)
            if r!='Fair':
                v=q[q.k==6].lo.iloc[0];add('lower vs '+r,v,'>0',v>0)
        t=pd.DataFrame(thr).query('market==@m').set_index('scenario')
        v=t.loc['base','dcagr'];add('CAGR',v,'>=0.005',v>=.005)
        v=t.loc['base','dmdd'];add('drawdown',v,'>=-0.01',v>=-.01)
        v=t.drop('base').dcagr.min();add('stress',v,'>=0',v>=0)
        v=pd.DataFrame(rob).query('market==@m and k==3').remaining_log.iloc[0]
        add('omit3',v,'>=0',v>=0)
    save(gates,'gates')
    print('All gates passed?',pd.DataFrame(gates).groupby('market').passed.all().to_dict())
if __name__=='__main__':main()
