"""F7 native accounts, with EU breadth anchored at 159 as in ET58C."""
from common59 import *
import native58
r=native58.r
import warnings
def run(m,extra=None):
    stem='' if extra is None else 'source_'
    macro=pd.read_csv(R/'macro.csv',parse_dates=['date']).set_index('date')
    plan=pd.read_csv(R/'plans'/f'{m}_F7.csv',parse_dates=['date','known']).set_index('date')
    module,engine=r.market.load_reentry(R/'inputs')
    ref=pd.read_csv(OLD/('native_'+m+'_nav.csv.gz'),parse_dates=['date'],dtype={'n':str})
    d=pd.read_csv(OUT/f'plans_{m}.csv',parse_dates=['date','known'])
    saved={};metrics=[];nav=[];orders=[];audit=[];aliases=[]
    prepare=r.market.prepare;cache=r.C;meta=r.market.metadata
    if m=='EU':
        cache=OLD/'191/m2_work/corrette'
        r.market.metadata=lambda x:pd.concat([meta(x),catalog()[['family','isin']]]) if x=='EU' else meta(x)
        code=inspect.getsource(prepare).replace('native_gross(cl,us)','native_gross(cl.iloc[:,:159],us)').replace('    gap1=fraction','    full_gaps=gaps;gaps=gaps.iloc[:,:159]\n    gap1=fraction').replace('    op,lo,cl,prev,gaps=', '    gaps=full_gaps\n    op,lo,cl,prev,gaps=')
        assert code.count('[:,:159]')==2
        env=dict(vars(r.market));exec(code,env);prepare=env['prepare']
    names=list(d.rule.unique());control={'F159':'159','F191':'191','D159':'D159','D191':'D191','D159_A1H2':'D159','D191_A1H2':'D191'}
    if m!='EU':control['CAT']='159'
    if extra is not None:
        d=extra
        names=list(d.rule.unique())
        control={}
    for name in list(control)+sorted(set(names)-set(control)):
        g=d[d.rule.eq(name)].set_index('date')
        p=plan.copy()
        pd.testing.assert_index_equal(plan.index,g.index)
        assert plan.known.equals(g.known)
        p[AB]=g[AB]
        sig=tuple(p[AB].fillna('').itertuples(index=False,name=None))
        if sig not in saved:
            saved[sig]=(name,{})
            with warnings.catch_warnings():
                warnings.simplefilter('ignore',RuntimeWarning);pack0=prepare(m,cache,macro.loc[:r.END],end=r.END,plans=p.loc[:r.END])
            assert pack0.reserve.target.eq(1).all() and pack0.reserve.target_benchmark.eq(0).all()
            tape=r.policy.build_tapes(pack0)[0]['CONTROLLO']
            for fee,lag in r.CASES:
                v,j,qa=r.simulate(pack0,tape,'CONTROLLO',fee,lag,0,module,engine)
                assert qa['max_nav_error']<2.e-6
                tag=dict(market=m,account=name,bps=fee,lag=lag)
                nav.append(v.rename('nav').rename_axis('date').reset_index().assign(**tag))
                orders.append(j.assign(**tag))
                saved[sig][1][fee,lag]=(v,j,qa['max_nav_error'])
            print(m,len(saved),name,flush=True)
        alias,ledger=saved[sig]
        aliases.append(dict(market=m,rule=name,account=alias))
        for fee,lag in r.CASES:
            v,j,err=ledger[fee,lag]
            tag=dict(market=m,rule=name,account=alias,bps=fee,lag=lag)
            if name in control:
                z=ref[(ref.n==control[name])&(ref.bps==fee)&(ref.lag==lag)].set_index('date').nav
                assert v.index.equals(z.index)
                delta=abs(v-z).max();assert delta<2.e-6,(m,name,fee,lag,delta)
                audit.append(dict(**tag,ref=control[name],n=len(v),max_error=delta))
            for year in (2020,2022):
                u=v.loc[str(year):];o=j[j.date>=u.index[0]]
                t=g[(g.index>=u.index[0])&(g.index<END)]
                metrics.append(dict(**tag,year=year,start=u.index[0],end=u.index[-1],initial=u.iloc[0],final=u.iloc[-1],cagr=(u.iloc[-1]/u.iloc[0])**(365.2425/(u.index[-1]-u.index[0]).days)-1,mdd=(u/u.cummax()-1).min(),error=err,orders=len(o),fees=o.fee.sum(),plans=len(t),proposal=t.proposal.sum(),calibrated=t.calibrated.sum(),accepted=t.accepted.sum(),changed=t.changed.sum()))
    if not stem:save59(audit,'parity_'+m)
    save59(aliases,stem+'aliases_'+m);save59(metrics,stem+'accounts_'+m)
    pack(pd.concat(nav),TMP/(stem+m+'_nav.csv.gz'));pack(pd.concat(orders),TMP/(stem+m+'_orders.csv.gz'))
    export(pd.concat(orders).drop(columns='price'),stem+'orders_'+m)
    t=pd.concat(nav);t['series']=t.account+'_'+t.bps.astype(str)+'_'+t.lag.astype(str)
    export(t.pivot(index='date',columns='series',values='nav').reset_index(),stem+'nav_'+m)
if __name__=='__main__':run(sys.argv[1])
