from lock129 import *
def read(m,prefix):
    return pd.concat([rd(k) for k in sorted(out.glob(prefix+'_'+m+'*.csv.gz'))],ignore_index=True)
def score():
    contrasts=[];pool=[];cases=[];bns=[];summary=[];matched=[];local=[];preds=[]
    scored=rd('et99/out/scored_held.csv')
    for m in M:
        a=rd(out/f'accounts_{m}.csv').set_index('key')
        mo=read(m,'months');t=mo.pivot(index='month',columns='key',values='log')*1.e4
        fees=mo.pivot(index='month',columns='key',values='fee').mean()*1e4
        assert t.shape==(58,50) and t.notna().all().all()
        nav=read(m,'nav').set_index('date')
        assert nav.index.is_monotonic_increasing and nav.index.is_unique
        v=nav.loc['2022':];r=v.pct_change().iloc[1:]
        yrs=(pd.Timestamp(v.index[-1])-pd.Timestamp(v.index[0])).days/365.2425
        f=read(m,'orders');assert set(f.key)==set(a.index)
        for key,row in a.iterrows():
            plan,d,size,sc=key.split('-')
            ref='-'.join([plan,d,'base',sc]);diff=t[key]-t[ref]
            w=a.loc[ref]
            assert abs(diff.sum()/1e4-np.log(row.final/w.final))<1e-8
            tx=f[(f.key==key)&(f.date>='2022')]
            assert len(tx)==row.orders and abs(tx.fee.sum()-row.fees)<1e-6
            assert np.isclose(row.cagr,100*((v[key].iat[-1]/v[key].iat[0])**(1/yrs)-1))
            assert np.isclose(row.vol,100*r[key].std()*np.sqrt(252))
            assert np.isclose(row.dd,100*(v[key]/v[key].cummax()-1).min())
            assert ((tx.fee-(1+abs(tx.notional)*(.003 if sc in ['joint','cost'] else .0015))).abs()<1e-8).all()
            cases.append(dict(market=m,key=key,**row.to_dict(),fee_bp=fees[key],dcagr=row.cagr-w.cagr,ddd=row.dd-w.dd,
                     dvol=row.vol-w.vol,dworst=row.worst3-w.worst3,dlog_bp=diff.mean(),wins=(diff>1.e-6).sum(),
                     minus3_log_pct=diff.nsmallest(55).sum()/100,d24=row.cagr24-w.cagr24))
            if sc!='base' or size=='base':continue
            for b in dict.fromkeys([ref,'UNICA-fixed-base-base',plan+'-'+d+'-cassa-base']):
                if b==key:continue
                target=min(r[key].std(),r[b].std())
                def scale(x):
                    factor=target/x.std();x=x*factor
                    capital=np.r_[1,(1+x).cumprod()]
                    return factor,100*(capital[-1]**(1/yrs)-1),100*(capital/np.maximum.accumulate(capital)-1).min()
                s,g,dd=scale(r[key]);su,gu,du=scale(r[b])
                matched.append([m,key,b,100*target*np.sqrt(252),s,g,dd,su,gu,du,g-gu])
        for p in lib.MAIN:
            def ret(s,d='vol'):return t['-'.join([p,d,s,'base'])]
            x=ret('insieme')-ret('base');y=ret('pesi')-ret('base');z=ret('cassa')-ret('base')
            comps=dict(net=x,relative=x-z,weights=y,cash=z,interaction=x-y-z,stop=x-ret('insieme','fixed')+ret('base','fixed'),combined=ret('insieme')-ret('base','fixed'))
            if p=='UNICA':
                for s in ['tilt','cap']:comps[s]=ret(s)-ret('insieme')
            for comp,delta in comps.items():
                contrasts.append([m,p,comp,delta.nsmallest(55).sum()/100,delta.loc['2024':].mean()]);pool.append(delta.to_numpy())
        plans=read(m,'plans')
        for (p,s),g in plans.groupby(['plan','size']):
            assert len(g)==58
            local.append([m,p,s,len(g),sum(abs(g.a1-g.w1)+abs(g.a2-g.w2)>1e-10),100*g.amount.mean(),
                100*g.budget.mean(),100*g.risk.mean(),100*g.fixed.mean(),100*abs(g.error).max(),sum(g.error>1.e-10),
                g.hhi.mean(),100*g.predicted_vol.mean(),g.predicted_vol.count(),g.fallback.sum()])
        lab=scored[(scored.market==m)&scored.scored].set_index(['date','ticker']).ret
        pair=plans[plans['size']=='tilt'].set_index('date')
        other=plans[(plans['size']=='insieme')&(plans.plan=='UNICA')].set_index('date')
        assert np.allclose(pair.amount,other.amount,atol=1.e-12,rtol=0.)
        for dt,u in pair.iterrows():
            obs=lab.get((dt,u.a),np.nan)-lab.get((dt,u.b),np.nan)
            delta=u.a1-other.loc[dt,'a1']
            preds.append([m,dt,u.a,u.b,u.pred,obs,delta,delta*obs*10000])
    vals=np.array(pool).T;assert vals.shape==(58,48)
    n=len(vals);mu=vals.mean(axis=0)
    for size in (6,3,12):
        rng=np.random.default_rng(20261212)
        i=(rng.integers(n,size=(12000,-(-n//size),1))+np.arange(size))%n
        err=vals[i.reshape(12000,-1)[:,:n]].mean(axis=1)-mu
        sd=err.std(axis=0,ddof=1);q=np.quantile((abs(err)/np.where(sd>1.e-12,sd,np.inf)).max(axis=1),.95)
        for label,v,se in zip(contrasts,mu,sd):
            h=q*se if se>1.e-12 else np.nan
            bns.append([*label,size,v,v-h,v+h])
    acc=pd.DataFrame(cases)
    for (m,p,s),g in acc[(acc.stop=='vol')&(acc['size']!='base')].groupby(['market','plan','size']):
        assert len(g)==4;f=g[g.scenario=='base'].iloc[0];stress=g[g.scenario!='base']
        keep=f.ddd>=1 and f.dworst>=0 and f.dcagr>=-.5 and stress.ddd.min()>=-1 and stress.dcagr.min()>=-.5
        summary.append([m,p,s,f.dcagr,f.ddd,f.dworst,stress.dcagr.min(),stress.ddd.min(),f.minus3_log_pct,keep])
    write(acc,'all')
    write(pd.DataFrame(matched,columns='market key comparison target_vol scale cagr dd scale_ref cagr_ref dd_ref dcagr'.split()),'matched')
    write(pd.DataFrame(local,columns='market plan size n changed amount budget risk fixed maxerr over hhi predicted_vol valid fallback'.split()),'local')
    write(pd.DataFrame(preds,columns='market date a b forecast observed shift contribution_bp'.split()),'pairs')
    write(pd.DataFrame(bns,columns='market plan comparison minus3_log_pct since24_bp block mean_bp lo hi'.split()),'bands')
    write(pd.DataFrame(summary,columns='market plan size dcagr ddd dworst min_stress min_dd minus3_log_pct pass_screen'.split()),'screen')
if __name__=='__main__':score()
