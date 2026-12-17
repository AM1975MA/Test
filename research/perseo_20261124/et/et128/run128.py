"""Path controls, stop decision audit and independent account ledgers."""
from lock128 import *
prior.out=out
write=prior.write
MAIN=['UNICA','PO_equal']
ALL=MAIN+['PO_mv','OO_equal','VO_equal']
DIST=['fixed','vol','tail','wide','off']
def archive(name):
    return pd.concat([rd(k) for k in sorted(Path('et127/out').glob(name+'*.csv.gz'))],ignore_index=True)
def simulate(c,module,engine,a,z,dist,sc,rule):
    bps,lag,slip=c.CASES[sc]
    q,tape=c.delayed(a.q,z) if lag else (a.q.copy(),z)
    q['_u93_entry']=False
    q['_u93_distance']=np.vstack((dist[0],dist[:-1])) if lag else dist
    ctrl=c.src.policy.new_controller(module,a,q,False,lag)
    q['_reentry_controller']=ctrl
    if rule=='lock':
        stop=ctrl.stop
        def step(k,*args):
            if a.days[k]>=c.START:
                ctrl.rule='LOCK1';ctrl.config=module.RULES['LOCK1']
            return stop(k,*args)
        ctrl.stop=step
    trades=[];stops=[]
    book=engine(q,q['events'],policy='IMMEDIATE',risk_on=True,fee=0.,fast_stop=True,ordinary_alarm=False,lock_days=3,
                exposure_timing='PREVIOUS',stop_timing='PREVIOUS',broker=dict(initial=c.INITIAL,ticket=1.,impact=bps/10000),
                stop_friction=slip/10000,event_log=stops,broker_log=trades,selection_hook=lambda k,*args:tape[k].copy())
    nav,fills,err=c.equity_check(q,book,trades,stops,bps)
    assert err<1e-7 and np.all(nav>0)
    return dict(nav=pd.Series(nav,index=a.days),fills=fills,book=book,q=q,stops=stops,err=err)
def audit(h,plan,q,names,qty,dist,missing,stops,local,thresholds):
    # Same holdings directly after the rebalance and immediately before the stop.
    hits={}
    for s in stops:
        k=s['signal_index'];j=names.get_loc(s['ticker'])
        if h.days[k].year>=2022:
            qty[k,j]+=s['quantity']*10000
            hits[k,j]=s['fill_price']
    kk,jj=np.where((qty>1.e-7)&(h.days.year>=2022)[:,None])
    kk,jj=kk[kk<len(qty)-1],jj[kk<len(qty)-1]
    fired=0
    for k,j in zip(kk,jj):
        op=q['O'][k,j];lo=q['L'][k,j];last=q['PC'][k,j]
        ok=q['observed'][k,j]
        prices={}
        for d in DIST:
            b=last*(1-dist[d][k,j])
            hit=ok and (op<=b or (q['low_observed'][k,j] and lo>0 and lo<=b))
            if hit:prices[d]=min(op,b)
        assert ('fixed' in prices)==((k,j) in hits)
        thresholds.append([plan,h.days[k].date(),names[j],dist['vol'][k,j],dist['tail'][k,j],int(missing['vol'][k,j]),int(missing['tail'][k,j]),int(ok)])
        if 'fixed' not in prices:continue
        fired+=1;assert abs(prices['fixed']-hits[k,j])<1e-8
        avail=k+5<len(qty) and q['observed'][k+5,j]
        end=q['O'][k+5,j] if avail else np.nan
        for d in DIST:
            x=prices.get(d);act=x is not None
            raw=(x-end)/op*1e4 if act else 0.
            cost=(x*.0015+1/qty[k,j])/op*1e4 if act else 0.
            local.append([plan,h.days[k].date(),names[j],d,dist[d][k,j],act,avail,
                          raw if avail else np.nan,cost,raw-cost if avail else np.nan])
    assert fired==len(hits)
def run(m):
    import engine96 as e
    import stop_rules
    c=e.c;module=c.engines()[0];engine=stop_rules.extended_engine(module)
    rows=[];months=[];trades=[];series=[];checks=[];local=[];thresholds=[];logs=[]
    p=rd('et127/out/plans.csv').query('market==@m')
    ref=archive('nav_'+m);ref.index=pd.to_datetime(ref.pop('date'))
    old=archive('orders_'+m);old.date=pd.to_datetime(old.date)
    with e.data(m) as h:
        pk,t,names=prior.widen(h,p)
        dist,missing,lock=prepare(h,names)
        assert lock==[s for s in (out/'frozen.txt').read_text().splitlines() if s.startswith(m+' ')]
        for d,threshold in [('fixed',.055),('wide',.08),('off',1.)]:
            dist[d]=np.full_like(dist['vol'],threshold)
            dist[d][h.days.year<2022]=.055
        grid,_=prior.prepare(h,p,pk,t,names);grid['UNICA']=(pk,t)
        print(m,'ready',flush=True)
        for sc in c.CASES:
            base=c.run_native(h.pk,h.tape,sc)
            for plan in (ALL if sc=='base' else MAIN):
                a,z=grid[plan]
                for d in (DIST if sc=='base' else DIST[:3]):
                    for rule in (['shock','lock'] if plan in MAIN and sc=='base' and d in DIST[:3] else ['shock']):
                        code='-'.join((plan,d,rule,sc))
                        obj=simulate(c,module,engine,a,z,dist[d],sc,rule)
                        v=obj['nav'];o=obj['fills'];idx=v.index>=c.START
                        pd.testing.assert_series_equal(v.loc[:v[idx].index[0]],base['nav'].loc[:v[idx].index[0]],atol=1.e-7,rtol=0.)
                        if d in ['fixed','off'] and rule=='shock':
                            if plan=='UNICA' and d=='fixed':prior.check(base,obj)
                            tag=plan+('_off_' if d=='off' else '_on_')+sc
                            if tag in ref:
                                error=prior.check(dict(nav=ref[tag],fills=old.loc[old.key==tag,c.FILLS]),obj)
                                checks.append([code,tag,len(o),error])
                        q=obj['q'];n=len(v);days=v.index.get_indexer(o.date);tick=names.get_indexer(o.ticker)
                        assert min(days)>=0 and min(tick)>=0
                        flow=np.zeros_like(q['O']);np.add.at(flow,(days,tick),(o.notional/o.price).values)
                        qty=flow.cumsum(0);fees=np.bincount(days,weights=o.fee,minlength=n)
                        cash=10000-np.bincount(days,weights=(o.fee+o.notional),minlength=n).cumsum()
                        bal=np.r_[10000,cash[:-1]+(qty[:-1]*q['O'][1:]).sum(1)];er=max(abs(bal-v.values))
                        assert er<1e-7 and cash.min()>-1e-7 and qty.min()>-1e-7
                        assert (qty>1.e-7).sum(1).max()<=2 and not (days==n-1).any()
                        a1=o[o.date>=c.START];stops=int(a1.kind.eq('STOP').sum())
                        if d=='off':assert stops==0
                        ledger=obj['book']['ledger'];exposure=((qty*q['O']).sum(1)/v.values)[idx]
                        assert max(exposure)<1.001
                        years=(v.index[-1]-v[idx].index[0]).days/365.2425
                        k1=v[idx].groupby(v[idx].index.to_period('M')).first()
                        ii=v.index.searchsorted(k1.index.to_timestamp())
                        assert len(ii)==59 and np.allclose(k1.values,v.iloc[ii].values)
                        ls=np.diff(np.log(k1.values));cum=np.r_[0,fees.cumsum()]
                        for j,ret in enumerate(ls):
                            x,y=ii[j:j+2]
                            months.append([code,str(k1.index[j]),ret,(cum[y]-cum[x])/v.iat[x]])
                        rec=[s for s in obj['stops'] if h.days[s['signal_index']]>=c.START]
                        assert len(rec)==stops
                        for s in rec:
                            k=s['signal_index'];j=names.get_loc(s['ticker'])
                            x=s['threshold']
                            assert x==q['_u93_distance'][k,j] and x>=.055 and x<=.12
                            assert abs(s['raw_price']-min(q['O'][k,j],q['PC'][k,j]*(1-x)))<1.e-8
                            logs.append([code,h.days[k].date(),names[j],x,int(s['opening_breach']),s['carried_quantity']==0])
                        if sc=='base' and rule=='shock' and d=='fixed':
                            audit(h,plan,q,names,qty,dist,missing,rec,local,thresholds)
                        rows.append(dict(key=code,plan=plan,stop=d,reentry=rule,scenario=sc,orders=len(a1),stops=stops,
                              reentries=int(obj['book']['risk_trace'][idx,5].sum()),fees=a1.fee.sum(),
                              annual_turnover=(abs(a1.notional.values)/v.loc[a1.date].values).sum()/years,
                              invested=100*exposure.mean(),blocked=ledger[idx,11].sum(),stale=ledger[idx,20].sum(),
                              error=max(er,obj['err']),cagr24=prior.stats(v,'2024')['cagr'],worst3=100*np.expm1(np.sort(ls)[:3]).mean(),**prior.stats(v,c.START)))
                        trades.append(o.assign(key=code));series.append(v.rename(code))
            print(m,sc,len(rows),flush=True)
        assert len(rows)==49 and len(checks)==13
        prior.pack(pd.concat(series,axis=1).rename_axis('date').reset_index(),'nav_'+m)
        prior.pack(pd.concat(trades,ignore_index=True),'orders_'+m)
        for name,val,cols in [('months',months,'key month log fee'),('stops',logs,'key date ticker distance gap new'),
          ('local',local,'plan date ticker stop distance sold valid raw_bp cost_bp net_bp'),
          ('distances',thresholds,'plan date ticker vol tail fallback_vol fallback_tail observed')]:
            prior.pack(pd.DataFrame(val,columns=cols.split()),name+'_'+m)
        write(pd.DataFrame(checks,columns=['key','archive','orders','error']),'checks_'+m)
        write(pd.DataFrame(rows),'accounts_'+m)
        print(m,'finished',flush=True)
if __name__=='__main__':launch(run)
