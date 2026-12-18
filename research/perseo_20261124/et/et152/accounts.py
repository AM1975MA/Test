import sys
sys.path.insert(0,'et127')
from sim import *
from concurrent.futures import ProcessPoolExecutor
Z=Path('et152')
def run152(m):
    import engine96 as e
    p=rd(Z/'plans.csv').query('market==@m')
    old=rd(out/'plans.csv').query("market==@m and rule=='OO'").copy();old['rule']='legacy'
    prior=rd(out/'all.csv').query('market==@m').set_index('key')
    rows=[];legs=[];logs=[];trades=[]
    with e.data(m) as h:
        f=pd.concat([p,old]);pk,t,names=widen(h,f);grid,plans=prepare(h,f,pk,t,names)
        candidates={r:grid[r+'_slot'] for r in f.rule.unique()};candidates['UNICA']=(pk,t)
        dates=sorted(p.date.unique());ix=h.days.get_indexer(dates)
        assert len(ix)==34 and min(ix)>0
        for row in p.itertuples():
            if row.wa==row.wb==1:continue
            u,z=candidates[row.rule];i=h.days.get_loc(row.date)
            j=i+1+np.flatnonzero(u.q['events'][i+1:])[0] if u.q['events'][i+1:].any() else len(t)
            for ticker,scale in [(row.a,row.wa),(row.b,row.wb)]:
                k=names.get_loc(ticker);z[i:j,-2]+=z[i:j,k]*(1-scale);z[i:j,k]*=scale
            assert np.allclose(z.sum(1),t.sum(1))
        base=e.c.run_native(h.pk,h.tape,'base');days=h.days
        raw=h.raw;dateidx=pd.DatetimeIndex(raw['dates']);tick=pd.Index(raw['names'])
        def price(i,k):
            a=dateidx.get_loc(days[i]);b=tick.get_loc(names[k])
            if not (raw['volume'][a:a+5,b]>0).all():return np.nan
            return raw['close'][a+4,b]/raw['open'][a,b]-1
        for rule,(u,z) in candidates.items():
            obj=e.c.run_native(u,z,'base');v=obj['nav'];o=obj['fills']
            if rule=='UNICA':check(base,obj)
            if rule in ['legacy','UNICA']:
                ref=prior.loc['OO_slot_on_base' if rule=='legacy' else 'UNICA_on_base']
                rec=stats(v,'2022')
                for k in ['cagr','dd','final']:assert abs(rec[k]-ref[k])<1e-6,(k,rule,rec[k],ref[k])
                if rule=='legacy':continue
            assert np.allclose(v.loc[:dates[0]],base['nav'].loc[:dates[0]],rtol=0,atol=1e-7)
            q=obj['q'];di=days.get_indexer(o.date);tj=names.get_indexer(o.ticker)
            assert min(di)>=0 and min(tj)>=0
            flow=np.zeros_like(q['O']);stop=np.zeros_like(flow)
            np.add.at(flow,(di,tj),(o.notional/o.price).values)
            np.add.at(stop,(di,tj),np.where(o.kind=='STOP',o.notional/o.price,0))
            qty=flow.cumsum(0);cash=10000-np.bincount(di,weights=(o.fee+o.notional).values,minlength=len(v)).cumsum()
            diff=np.max(abs(v.values-np.r_[10000,cash[:-1]+(qty[:-1]*q['O'][1:]).sum(1)]))
            assert diff<1e-7 and qty.min()>-1e-7 and cash.min()>-1e-7
            active=o[o.date>='2024'].copy();active['rule']=rule;trades.append(active)
            account=v.loc['2024':];logs.append(account.rename(rule))
            ret=account.groupby(account.index.to_period('M')).first().pct_change().dropna()
            rows.append(dict(m=m,rule=rule,**stats(v,'2024'),orders=len(active),fees=active.fee.sum(),stops=(active.kind=='STOP').sum(),lossmonths=(ret<0).sum(),err=diff))
            for i in ix:
                pre=qty[i]-stop[i];exposure=pre*q['O'][i]/v.iloc[i]
                for scope,w in [('plan',z[i]),('held',exposure)]:
                    for k in np.flatnonzero(w[:-2]>1e-8):
                        legs.append([m,rule,days[i],scope,names[k],w[k],price(i,k)])
        pd.concat(logs,axis=1).to_csv(Z/('nav_'+m+'.csv'),index_label='date',float_format='%.14g')
        pd.concat(trades).to_csv(Z/('fills_'+m+'.csv.gz'),index=False,compression={'method':'gzip','mtime':0})
    print(m,'ok',flush=True)
    return rows,legs
if __name__=='__main__':
    with ProcessPoolExecutor(3) as pool:r=list(pool.map(run152,M))
    pd.DataFrame(sum([x[0] for x in r],[])).to_csv(Z/'accounts.csv',index=False)
    pd.DataFrame(sum([x[1] for x in r],[]),columns='m rule date scope ticker weight gain'.split()).to_csv(Z/'legs.csv',index=False)
