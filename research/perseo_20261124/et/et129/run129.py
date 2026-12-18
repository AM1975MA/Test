from lock129 import *
def archive(name):
    return pd.concat([rd(k) for k in sorted(Path('et128/out').glob(name+'*.csv.gz'))],ignore_index=True)
def run(m):
    import engine96 as e
    import stop_rules
    c=e.c;module=c.engines()[0];engine=stop_rules.extended_engine(module)
    rows=[];months=[];trades=[];series=[];checks=[];logs=[]
    ref=archive('nav_'+m);ref.index=pd.to_datetime(ref.pop('date'))
    old=archive('orders_'+m);old.date=pd.to_datetime(old.date)
    with e.data(m) as h:
        grid,names,dist,lines,_=build(h)
        assert lines==[s for s in (out/'frozen.txt').read_text().splitlines() if s.startswith(m+' ')]
        print(m,'ready',flush=True)
        for sc in c.CASES:
            base=c.run_native(h.pk,h.tape,sc)
            for plan,(a,z,tapes) in grid.items():
                target=.055*z[:,:-2].sum(1)
                if c.CASES[sc][1]:target=np.r_[target[0],target[:-1]]
                for d in (['fixed','vol'] if sc=='base' else ['vol']):
                    for size,tape in tapes.items():
                        code='-'.join((plan,d,size,sc))
                        obj=lib.simulate(c,module,engine,a,tape,dist[d],sc,'shock')
                        v=obj['nav'];o=obj['fills'];idx=v.index>=c.START
                        pd.testing.assert_series_equal(v.loc[:v[idx].index[0]],base['nav'].loc[:v[idx].index[0]],atol=1.e-7,rtol=0.)
                        if size=='base':
                            tag='-'.join((plan,d,'shock',sc))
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
                        # Restore quantities sold intraday to measure live exposure just after opening orders.
                        st=o.kind.eq('STOP').values
                        np.add.at(qty,(days[st],tick[st]),-(o.notional/o.price).values[st])
                        live=(qty[:,:-2]*q['O'][:,:-2])/v.values[:,None]
                        risk=(live*q['_u93_distance'][:,:-2]).sum(1)
                        test=idx.copy();test[-1]=False
                        delta=risk-target;bad=delta>1.e-8
                        assert live.min()>-1e-8 and live.sum(1).max()<1.001
                        rows.append(dict(key=code,plan=plan,stop=d,size=size,scenario=sc,orders=len(a1),stops=stops,
                              days=test.sum(),days_over=bad[test].sum(),pct_over=100*bad[test].mean(),
                              max_risk=100*risk[test].max(),avg_risk=100*risk[test].mean(),max_gap=100*delta[test].max(),
                              mean_excess=100*delta[test].clip(min=0).mean(),pre_exposure=100*live[test].sum(1).mean(),
                              reentries=int(obj['book']['risk_trace'][idx,5].sum()),fees=a1.fee.sum(),
                              annual_turnover=(abs(a1.notional.values)/v.loc[a1.date].values).sum()/years,
                              invested=100*exposure.mean(),blocked=ledger[idx,11].sum(),stale=ledger[idx,20].sum(),
                              error=max(er,obj['err']),cagr24=prior.stats(v,'2024')['cagr'],worst3=100*np.expm1(np.sort(ls)[:3]).mean(),**prior.stats(v,c.START)))
                        trades.append(o.assign(key=code));series.append(v.rename(code))
            print(m,sc,len(rows),flush=True)
        assert len(rows)==50 and len(checks)==10
        prior.pack(pd.concat(series,axis=1).rename_axis('date').reset_index(),'nav_'+m)
        prior.pack(pd.concat(trades,ignore_index=True),'orders_'+m)
        for name,val,cols in [('months',months,'key month log fee'),('stops',logs,'key date ticker distance gap new')]:
            prior.pack(pd.DataFrame(val,columns=cols.split()),name+'_'+m)
        write(pd.DataFrame(checks,columns=['key','archive','orders','error']),'checks_'+m)
        write(pd.DataFrame(rows),'accounts_'+m)
        print(m,'finished',flush=True)
if __name__=='__main__':launch(run)
