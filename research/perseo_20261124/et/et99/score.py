"""Outcomes are joined after both forecast freezes. All inference uses monthly observations."""
from estimate import *
from sklearn.metrics import roc_auc_score
def evaluate():
    db,_=z.panel()
    y=labels(db)
    x=pd.concat([read('held'),unpack('alternatives')],ignore_index=True).merge(y,on=ID+['role'],how='left',validate='1:1')
    x['scored']=x.ok&x.gap.notna()
    x['up']=x.gap.ge(.05).where(x.scored).astype(float);x['down']=x.gap.le(-.05).where(x.scored).astype(float)
    x['clean']=~(x.fallback_high|x.fallback)
    for h in MOD:
        x[h+'_bu']=(x.up-x[h+'_up'])**2
        x[h+'_bd']=(x.down-x[h+'_down'])**2
        x[h+'_score']=x[h+'_bu']+x[h+'_bd']
        x[h+'_dir']=x[h+'_up']-x[h+'_down']
    t=x[x.role=='held']
    assert len(t)==348 and t.scored.sum()==340
    write(t,'scored_held')
    pack(x[x.role=='alt'][ID+['end','scored','ret','median','gap','up','down']],'labels_alt')
    a=read('wider').merge(previous('et83/out/events')[K+['status','net','gross','action']],on=K+['action'],validate='1:1')
    a['valid']=a.status=='ok'
    for k,j in zip(ROLES,['old','challenger']):
        f=x[x.role==k].set_index(ID)[['ret','gap','up','down','n','scored','clean']+[h+'_'+v for h in MOD for v in ['down','score']]]
        a=a.merge(f.add_prefix(k+'_').reset_index().rename(columns={'ticker':j}),on=K+[j],validate='1:1')
    u=a[a.valid]
    assert len(u)==146 and u.gate.sum()==52
    assert u.held_scored.all() and u.alt_scored.all()
    assert np.allclose((u.alt_gap-u.held_gap)*u.weight,u.gross) and np.allclose(u.net,u.gross-u.cost)
    a['ready']=(a.held_n>=12)&(a.alt_n>=12)
    a['ridge_net']=a.ridge_gross-a.cost
    a['zero_net']=0.
    a['always_go']=True;a['never_go']=False;a['veto92_go']=a.held_raw_up<=a.alt_raw_up
    a['ridge_go']=a.ridge_net>1e-12
    a['real_acquired']=a.weight*a.alt_gap.clip(lower=0)
    a['real_avoided']=a.weight*(-a.held_gap).clip(lower=0)
    a['real_sacrificed']=a.weight*a.held_gap.clip(lower=0)
    a['real_assumed']=a.weight*(-a.alt_gap).clip(lower=0)
    a['real_tail']=a.real_sacrificed*a.held_up
    a['real_absolute_up']=a.weight*a.held_ret.clip(lower=0)
    a['real_absolute_down']=a.weight*(-a.held_ret).clip(lower=0)
    for h in MOD+['zero','ridge']:
        a[h+'_mse']=(a[h+'_net']-a.net)**2
    for h in MOD+['always','never','veto92','ridge']:
        a[h+'_pay']=a.net.where(a[h+'_go'],0).where(a.valid)
        a[h+'_regret']=a.net.clip(lower=0)-a[h+'_pay']
    write(a,'proposals')
    scores=[];rank=[];money=[];error=[];lines=[];loo=[]
    for m in M:
        for role in ROLES:
            z0=x[(x.market==m)&(x.role==role)&x.scored]
            for sample,v in [('all',z0),('since24',z0[z0.month>='2024']),('clean',z0[z0.clean]),('ready',z0[z0.n>=12])]:
                for h in MOD:
                    cols=['up','down',h+'_up',h+'_down',h+'_bu',h+'_bd',h+'_score']
                    g=v.groupby('month')[cols].mean()
                    scores.append(dict(market=m,role=role,sample=sample,model=h,count=len(v),months=len(g),up=v.up.sum(),down=v.down.sum(),
                        **dict(zip(['observed_up','observed_down','pred_up','pred_down','brier_up','brier_down','brier'],g.mean()))))
            if role=='held':
                for dt,f in z0.groupby('date'):
                    assert len(f)==2
                    f=f.sort_values('slot')
                    item=dict(market=m,date=dt,month=dt[:7])
                    for h in MOD:
                        dy=f.gap.iat[0]-f.gap.iat[1]
                        diff=f[h+'_dir'].iat[0]-f[h+'_dir'].iat[1]
                        side=np.sign(diff) if abs(diff)>1e-12 else 0
                        item[h+'_hit']=.5 if side==0 or abs(dy)<=1e-12 else float(dy*side>0)
                        item[h+'_gain']=side*dy;item[h+'_side']=side
                    rank.append(item)
        e=a[(a.market==m)&a.valid];p=e[e.gate]
        for date in p.date:
            sub=p[p.date!=date]
            loo.append(dict(market=m,excluded=date,n=len(sub),cal_net=sub.cal_pay.sum(),always_net=sub.always_pay.sum(),
                       skill_zero=(sub.zero_mse-sub.cal_mse).mean(),skill_raw=(sub.raw_mse-sub.cal_mse).mean()))
        for sample,f in [('main',p),('since24',p[p.month>='2024']),('ready',p[p.ready]),('all154',e),('rejected',e[~e.gate]),('all_ready',e[e.ready])]:
            for h in MOD+['zero','ridge']:
                v=f[h+'_net'];positive=f.net.gt(0)
                error.append(dict(market=m,sample=sample,model=h,n=len(f),actual=f.net.mean(),forecast=v.mean(),mse=f[h+'_mse'].mean(),
                        mae=(v-f.net).abs().mean(),auc=roc_auc_score(positive,v) if positive.nunique()==2 else np.nan,
                        gross_positive=(v+f.cost>1e-12).sum() if h!='zero' else np.nan,net_positive=(v>1e-12).sum()))
            for role in ROLES:
                for h in MOD:
                    lines.append(dict(market=m,sample=sample,model=h,role=role,n=len(f),actual_up=f[role+'_up'].mean(),
                        pred_up=f[role+'_'+h+'_up'].mean(),actual_down=f[role+'_down'].mean(),pred_down=f[role+'_'+h+'_down'].mean(),
                        brier=f[role+'_'+h+'_score'].mean()))
            for h in MOD+['never','always','veto92','ridge']:
                yes=f[f[h+'_go']];no=f[~f[h+'_go']]
                money.append(dict(market=m,sample=sample,model=h,n=len(f),positive=(f.net>0).sum(),changes=len(yes),successful=(yes.net>0).sum(),
                    wrong=(yes.net<0).sum(),missed=(no.net>0).sum(),avoided=(no.net<0).sum(),success_value=yes.net.clip(lower=0).sum(),
                    cost_wrong=-yes.net.clip(upper=0).sum(),miss_value=no.net.clip(lower=0).sum(),saved_value=-no.net.clip(upper=0).sum(),
                    gross=yes.gross.sum(),cost=yes.cost.sum(),net=yes.net.sum(),regret=f[h+'_regret'].sum(),
                    sold_winner=yes.held_up.sum(),sold_bad=((yes.held_up==1)&(yes.net<0)).sum(),tail=yes.real_tail.sum(),
                    gain_refused=yes.real_sacrificed.sum(),loss_escaped=yes.real_avoided.sum(),acquired=yes.real_acquired.sum(),assumed=yes.real_assumed.sum(),
                    sacrificed_abs=yes.real_absolute_up.sum(),avoided_abs=yes.real_absolute_down.sum()))
    for v,n in [(scores,'scores'),(rank,'rank'),(error,'errors'),(money,'value'),(lines,'lines'),(loo,'exclude')]:write(v,n)
    return t,a
def bands(name,x,refs):
    ix=pd.period_range('2022-01','2026-10',freq='M').astype(str)
    frame=x.pivot(index='month',columns='market',values=refs).reindex(ix)
    arr=frame.to_numpy()
    n=len(arr);valid=np.isfinite(arr);common=valid.all(1).sum()
    assert n==58 and arr.shape[1]==6
    mu=np.nanmean(arr,axis=0);rows=[]
    for block in (6,3,12):
        rng=np.random.default_rng(20261212)
        i=((rng.integers(n,size=(12000,(n+block-1)//block,1))+np.arange(block))%n).reshape(12000,-1)[:,:n]
        total=valid[i].sum(1)
        means=np.divide(np.nansum(arr[i],axis=1),total,out=np.full(total.shape,np.nan),where=total>0)
        sd=np.nanstd(means,axis=0,ddof=1);ok=(valid.sum(0)>=24)&(common>=24)&(sd>1e-14)
        if ok.any():
            crit=np.quantile(np.abs((means[:,ok]-mu[ok])/sd[ok]).max(1),.95)
        else:crit=np.nan
        for j,(k,m) in enumerate(frame.columns):
            w=crit*sd[j] if ok[j] else np.nan
            rows.append(dict(family=name,block=block,market=m,reference=k,months=valid[:,j].sum(),common=common,estimate=mu[j],
                        low=mu[j]-w,high=mu[j]+w,informative=ok[j],active_columns=ok.sum()))
    return rows
def finish(t,a):
    h=t[t.scored].groupby(['market','month'],as_index=False)[[k+'_score' for k in MOD]].mean()
    for k in ['raw','freq']:h[k]=h[k+'_score']-h.cal_score
    b=bands('brier',h,['raw','freq'])
    y=a[a.valid&a.gate].copy()
    for k in ['raw','zero']:y[k]=y[k+'_mse']-y.cal_mse
    b+=bands('mse',y,['raw','zero'])
    w=read('months').pivot(index=['market','month'],columns='key',values='log').reset_index()
    for k in ['UNICA','F7']:w[k]=1200*(w.cal_base-w[k+'_base'])
    b+=bands('account_log_pp',w,['UNICA','F7'])
    write(b,'bands');write(h,'monthly');write(w,'log_changes')
    records=[]
    for m in M:
        f=read('accounts').query('market==@m')
        g=f.query("rule=='cal' and omit.isna()");base=g[g.scenario=='base'].iloc[0]
        omit=f.query("rule=='cal' and omit.notna()")
        extra=w[w.market==m].UNICA
        records.append(dict(market=m,n=base.decisions,delta=base.delta_cagr_UNICA,vs_F7=base.delta_cagr_F7,
            loss_dd_pp=-g.delta_maxdd_UNICA.min(),worst_stress=g[g.scenario!='base'].delta_cagr_UNICA.min(),
            no_best3_log_pp=(extra.sum()-extra.nlargest(3).sum())/12,
            omit_min=omit.delta_cagr_UNICA.min(),omit_max=omit.delta_cagr_UNICA.max()))
    write(records,'stability')
if __name__=='__main__':
    t,a=evaluate()
    finish(t,a)
    print(read('stability').round(5).to_string(index=False))
