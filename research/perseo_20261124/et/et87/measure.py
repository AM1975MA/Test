"""Evaluate the frozen signals and the account. No parameter selection."""
from risk import *
from sklearn.metrics import roc_auc_score,average_precision_score
def penalties(y,x):
    return float(np.mean((x-y)**2))
def score():
    db,meta=z.panel()
    p=read('signals').merge(read('weights'),on=K+['ticker','slot'],validate='one_to_one')
    def target(r):
        t=db[r.market,r.month];assert t.dt==r.date
        if not t.fit:return [False,np.nan,np.nan,np.nan]
        mu=np.median(t.y[t.V])
        if r.slot<0:
            assert t.ix[r.position-1]==r.ticker
            y=t.y[r.position-1]
        else:
            assert t.selected[r.slot]==r.ticker
            y=t.held[r.slot]
        return [bool(np.isfinite(y) and r.ok),mu,y,y-mu]
    top=unpack('probability');top=top[top.position<=10].copy()
    top['month']=top.date.str[:7];top['slot']=-1
    top=top.merge(p.groupby(K,as_index=False).freq.first(),on=K,validate='many_to_one')
    loss=[];alerts=[];pair=[];cal=[];months=[];allsets=[]
    for group,f in [('F7',p),('top10',top)]:
        f[['scored','median','ret','relative']]=[target(r) for r in f.itertuples()]
        f['bad']=(f.relative<=-.05).where(f.scored)
        f['winner']=(f.relative>=.05).where(f.scored)
        if group=='F7':
            f['cut']=np.where(f.full_chosen,f.target*.5,0.)
            f['gross_impact']=-f.cut*f.ret
            f['relative_impact']=-f.cut*f.relative
            write(f,'results')
        else:pack(f,'ten')
        for m in M:
            v=f[(f.market==m)&f.scored].copy()
            v['label']=v.bad.astype(int)
            for name in ['freq','vol','full']:v['loss_'+name]=(v[name]-v.label)**2
            per=v.groupby('month').agg(n=('ticker','size'),**{k:('loss_'+k,'mean') for k in ['freq','vol','full']})
            if group=='F7':
                for dt,r in per.iterrows():
                    months.append(dict(market=m,month=dt,valid=r.n,improve_freq=r.freq-r.full,improve_vol=r.vol-r.full))
                for dt,s in v.groupby('month'):
                    if len(s)!=2:continue
                    s=s.sort_values('slot')
                    item=dict(market=m,month=dt,single=(s.label.sum()==1))
                    for mod in ['full','vol']:
                        ds=s[mod].iat[0]-s[mod].iat[1]
                        dy=s.ret.iat[1]-s.ret.iat[0]
                        gap=dy*np.sign(ds)
                        item[mod+'_gap']=gap
                        item[mod+'_hit']=.5 if abs(ds)<=1.e-12 or abs(dy)<=1.e-12 else float(gap>0)
                        item[mod+'_slot']=int(ds<0) if abs(ds)>1.e-12 else -1
                    item['discord']=item['vol_slot']!=item['full_slot']
                    pair.append(item)
            for cut,s in [('all',v),('complete',v[v.month.isin(per.index[per.n==(2 if group=='F7' else 10)])]),('since24',v[v.month>='2024'])]:
                for mod in ['freq','vol','full']:
                    y=s.label;pred=s[mod]
                    loss.append(dict(market=m,group=group,sample=cut,model=mod,n=len(s),months=s.month.nunique(),
                        cases=y.sum(),base=y.mean(),prediction=pred.mean(),
                        brier=s.groupby('month')['loss_'+mod].mean().mean(),
                        auc=roc_auc_score(y,pred) if y.nunique()>1 else np.nan,
                        ap=average_precision_score(y,pred) if y.sum() else np.nan))
            for mod in ['vol','full']:
                for lo,hi in zip([0,.05,.10,.15,.20,.25],[.05,.10,.15,.20,.25,1.01]):
                    s=v[(v[mod]>=lo)&(v[mod]<hi)]
                    cal.append(dict(market=m,model=mod,group=group,lo=lo,hi=hi,n=len(s),cases=s.label.sum(),
                        actual=s.label.mean(),predicted=s[mod].mean()))
                if group=='F7':
                    for th in [3,5,8]:
                        s=v[v[mod+'_chosen']]
                        targ=v.relative<=-th/100
                        hits=s.relative<=-th/100
                        flags=f[(f.market==m)&f[mod+'_chosen']]
                        alerts.append(dict(market=m,model=mod,pp=th,n=len(v),cases=targ.sum(),issued=len(flags),rated=len(s),
                            tp=hits.sum(),fp=(~hits).sum(),fn=targ.sum()-hits.sum(),
                            precision=hits.mean(),recall=hits.sum()/targ.sum() if targ.sum() else np.nan,
                            winners=(s.relative>=th/100).sum(),bad_positive=(targ&(v.ret>0)).sum(),
                            red=(s.ret<0).sum(),avg=s.ret.mean(),avg_gap=s.relative.mean(),
                            benefit_pp=100*(-.5*s.target*s.ret).clip(lower=0).sum(),
                            missed_pp=100*(.5*s.target*s.ret).clip(lower=0).sum(),
                            impact_pp=100*(-.5*s.target*s.ret).sum()/per.shape[0]))
    for name,l in [('skill',loss),('detection',alerts),('pairs',pair),('calibration',cal),('predictive',months)]:write(l,name)
    e=pd.read_csv(H.parent/'et84/out/events.csv',float_precision='round_trip').query('accept').copy()
    b=read('challenger')[K+['ticker','full','full_flag','ok']].rename(columns={'ticker':'challenger'})
    j=e.merge(b,on=K+['challenger'],how='left',validate='one_to_one')
    assert len(j)==len(e) and j.ok.notna().all()
    j['damage']=j.net<=-.05;j['vetoed']=j.full_flag&j.ok
    j['saved']=((-j.net).clip(lower=0))*j.vetoed;j['foregone']=j.net.clip(lower=0)*j.vetoed
    write(j[K+['inc','challenger','full','ok','net','damage','vetoed','saved','foregone']],'swaps')
    print(pd.DataFrame(loss).query("group=='F7' and sample=='all'").round(5).to_string(index=False))
    print(pd.DataFrame(alerts).query("model=='full' and pp==5").round(4).to_string(index=False))
def bands():
    a=read('predictive')
    acct=read('months').pivot(index=['market','month'],columns='key',values='log').reset_index()
    for name in ['UNICA','F7']:acct['log_'+name]=12*(acct.full_base_C-acct[name+'_base_C'])
    a=a.merge(acct,on=['market','month'],how='outer',validate='1:1')
    assert len(a)==174
    rows=[];sens=[]
    for fam,metrics in [('prediction',['improve_freq','improve_vol']),('account',['log_UNICA','log_F7'])]:
        grid=a.pivot(index='month',columns='market',values=metrics)
        assert grid.index.tolist()==pd.period_range('2022-01','2026-10',freq='M').astype(str).tolist()
        n=len(grid);same=grid.notna().all(axis=1).to_numpy();count=same.sum()
        for k,m in grid.columns:
            col=grid[k,m]
            for label,seq in [('own',col),('common',col[same]),('since24',col[col.index>='2024-01'])]:
                x=seq.dropna().to_numpy()
                sens.append(dict(metric=k,market=m,sample=label,n=len(x),point=np.mean(x),median=np.median(x),
                    no_best=np.sort(x)[:-1].mean(),no_three=np.sort(x)[:-3].mean()))
        mu=grid[same].mean().values
        for b in [6,3,12]:
            rng=np.random.default_rng(20261212)
            i=((rng.integers(n,size=(12000,(n+b-1)//b,1))+np.arange(b))%n).reshape(12000,-1)[:,:n]
            denom=same[i].sum(1)
            raw=grid.fillna(0.).to_numpy()*same[:,None]
            vals=raw[i].sum(1)[denom>0]/denom[denom>0,None]
            sd=vals.std(0,ddof=1);ok=sd>1.e-14
            crit=np.quantile(np.abs((vals[:,ok]-mu[ok])/sd[ok]).max(1),.95) if ok.any() else np.nan
            for j,(k,m) in enumerate(grid.columns):
                w=crit*sd[j] if ok[j] and count>=24 else np.nan
                rows.append(dict(family=fam,metric=k,market=m,n=count,block=b,point=mu[j],lo=mu[j]-w,hi=mu[j]+w,replicates=len(vals)))
    write(rows,'bands');write(sens,'sensitivity')
if __name__=='__main__':score();bands()
