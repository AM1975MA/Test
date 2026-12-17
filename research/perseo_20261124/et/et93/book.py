"""ET95. Replay the two holdings with identical total exposure and native protections."""
from forecast import *
import conto as c
from concurrent.futures import ProcessPoolExecutor
import tempfile
def simulate(m):
    if m=='EU':
        from eu_clock import install
        install()
    p=get('plans').query('market==@m')
    marks=r.read('results').query('market==@m').groupby('date').scored.all()
    refnav=r.unpack('nav_'+m)
    reford=r.unpack('orders_'+m)
    log=[];matches=[];obs=[];nav=[];orders=[];dropped=[]
    root=c.src.R
    with tempfile.TemporaryDirectory() as work:
        tmp=Path(work)
        for k in ('plans','project','macro.csv','inputs'):(tmp/k).symlink_to(root/k)
        (tmp/'corrette').mkdir()
        np.savez(tmp/'corrette'/f'{m}.npz',**r.z.carica(m))
        c.src.R=tmp
        ctrl=c.controls(m)[0]
        pk,anchor=ctrl['UNICA']
        dates=pk.days[pk.q['events']]
        def adjust(rule,omit=()):
            tape=anchor.copy()
            for row in p.itertuples():
                if row.date in omit or not getattr(row,rule):continue
                k=pk.days.get_loc(row.date)
                j=[list(pk.q['tickers']).index(x) for x in (row.ticker0,row.ticker1)]
                assert pk.q['events'][k] and max(j)<tape.shape[1]-2
                after=dates[dates>pd.Timestamp(row.date)]
                end=pk.days.get_loc(after[0]) if len(after) else len(tape)
                assert (not len(after) and pd.isna(row.native)) or after[0]==pd.Timestamp(row.native)
                np.testing.assert_allclose(tape[k,j],[row.w0,row.w1],rtol=0,atol=1e-14)
                for slot,v in enumerate(j):assert (pk.q['d'+str(slot+1)][0,k:end]==v).all()
                tape[k:end,j]=anchor[k:end,j].mean(axis=1,keepdims=True)
            assert np.allclose(tape.sum(axis=1),1) and np.array_equal(anchor[:,-2:],tape[:,-2:]) and tape.min()>=-1.e-12
            return tape
        variants={**ctrl,**{k:(pk,adjust(k)) for k in ['equal','M','P']}}
        def run(rule,sc='base',omit=(),why=''):
            obj,tape=(pk,adjust(rule,omit)) if omit else variants[rule]
            a=c.run_native(obj,tape,sc)
            v=a['nav'];o=a['fills'];q=a['q']
            check=c.reconcile(pd.DataFrame(q['O'],index=v.index,columns=q['tickers']),o,c.CASES[sc][0])
            err=max(abs(check['nav']-v));assert err<1.e-7
            seg=v.loc[c.START:];fills=o.loc[o.date>=c.START]
            meta=c.summary(seg);key=rule+'_'+sc
            log.append(dict(market=m,key=key,rule=rule,scenario=sc,omit='|'.join(omit),why=why,orders=len(fills),
                 stops=(fills.kind=='STOP').sum(),reentry=int(a['book']['risk_trace'][v.index>=c.START,5].sum()),fees=fills.fee.sum(),
                 turnover=(fills.notional.abs()/v.loc[fills.date].values).sum()/meta['years'],err=err,**meta))
            if not omit:
                cols=['date','ticker','kind','notional','fee']
                if rule in ctrl:
                    prev=refnav[key+'_C']
                    assert np.array_equal(v.index.strftime('%Y-%m-%d'),refnav.date)
                    diff=max(abs(prev.values-v.values));assert diff<1e-7
                    original=reford[reford.key==key+'_C'][cols].copy()
                    original.date=pd.to_datetime(original.date)
                    pd.testing.assert_frame_equal(original.reset_index(drop=True),o[cols].reset_index(drop=True),rtol=0,atol=1e-7)
                    matches.append(dict(market=m,key=key,max_diff=diff,orders=len(original)))
                nav.append(v.rename(key));orders.append(o[cols].assign(key=key))
                days=seg.groupby(seg.index.to_period('M')).first()
                assert len(days)==59
                for d,x,y in zip(days.index,days.values,days.values[1:]):
                    obs.append(dict(market=m,key=key,month=str(d),log=np.log(y/x)))
            return v,o,meta['cagr']
        for sc in c.CASES:
            for rule in variants:
                res=run(rule,sc)
                if sc=='base' and rule=='P':base,baseord,orig=res
                if sc=='base' and rule=='UNICA':ref=res[2]
        for row in p[p.P].itertuples():
            dt=row.date
            v,o,mu=run('P',omit=[dt],why='one')
            assert max(abs((v-base).loc[:dt]))<1e-7
            def during(f):
                t=f[f.date>=dt]
                if pd.notna(row.native):t=t[t.date<row.native]
                return t[['date','ticker','kind','notional']].reset_index(drop=True)
            with_policy=during(baseord);without=during(o)
            same=with_policy.iloc[:,:3].equals(without.iloc[:,:3]) and np.allclose(with_policy.notional,without.notional,atol=1e-7,rtol=0.)
            dropped.append(dict(market=m,date=dt,changed=not same,scored=marks[dt],orders=len(with_policy),control=len(without),
                delta_without=100*(mu-ref),impact=100*(orig-mu)))
        if dropped:
            run('P',omit=[x['date'] for x in sorted(dropped,key=lambda x:-x['impact'])[:3]],why='three')
            miss=[x['date'] for x in dropped if not x['scored']]
            if miss:run('P',omit=miss,why='unscored')
        c.src.R=root
    pack(pd.concat(nav,axis=1).rename_axis('date').reset_index(),'nav_'+m)
    pack(pd.concat(orders,ignore_index=True),'orders_'+m)
    return dict(accounts=log,controls=matches,months=obs,episodes=dropped)
if __name__=='__main__':
    with ProcessPoolExecutor(3) as pool:a=list(pool.map(simulate,M))
    for k in a[0]:
        frame=pd.DataFrame(sum([x[k] for x in a],[]))
        if k=='accounts':
            for j in ['UNICA','F7','M','equal']:
                ref=frame[(frame.rule==j)&(frame.why=='')][['market','scenario','cagr','maxdd']].rename(columns={'cagr':'b','maxdd':'d'})
                frame=frame.merge(ref,on=['market','scenario'],validate='m:1')
                frame['vs_'+j]=100*(frame.cagr-frame.pop('b'))
                frame['dd_'+j]=100*(frame.maxdd-frame.pop('d'))
            print(frame.query("rule=='P' and why==''")[['market','scenario','cagr','maxdd','vs_UNICA','vs_equal','vs_M']].round(5).to_string(index=False))
        put(frame,k)
