"""ET92. Same D2 account states and F7 identities, only the alerted target is halved."""
from predict import *
import conto as c
from concurrent.futures import ProcessPoolExecutor
import tempfile
def counter(pk,tape,mode):
    # The book and its controller are fresh for each run. Before 2022 all policies coincide.
    module,native,_=c.engines()
    q=pk.q.copy();q['_u93_entry']=False
    q['risk_mode']=q['risk_mode'].copy()
    start=pk.days.searchsorted(c.START)
    obj=c.src.policy.new_controller(module,pk,q,False,0)
    q['_reentry_controller']=obj
    if mode=='A':
        q['risk_mode'][start:]=5
    elif mode=='B':
        # Extend only until the next scheduled event. A longer native lock stays binding.
        normal=obj.availability
        stop=obj.stop
        extra=np.zeros(len(q['tickers']),dtype=bool)
        def pause(k,j,*rest):
            if k>=start:extra[j]=True
            return stop(k,j,*rest)
        def cap(k,locked):
            if q['events'][k]:extra[:]=False
            permitted=normal(k,locked)
            permitted[extra]=0.
            return permitted
        obj.stop=pause;obj.availability=cap
    else:assert mode=='C'
    trades=[];stops=[]
    book=native(q,q['events'],policy='IMMEDIATE',risk_on=True,fee=0.,fast_stop=True,ordinary_alarm=False,
                lock_days=3,exposure_timing='PREVIOUS',stop_timing='PREVIOUS',
                broker=dict(initial=c.INITIAL,ticket=1.,impact=.0015),stop_friction=0.,
                event_log=stops,broker_log=trades,selection_hook=lambda k,*args:tape[k].copy())
    nav,fills,err=c.equity_check(q,book,trades,stops,15)
    assert err<1e-7
    return dict(nav=pd.Series(nav,index=pk.days),fills=fills,book=book,q=q,stops=stops)
def one(m):
    if m=='EU':
        from eu_clock import install
        install()
    p=read('predictions').merge(previous('et87/out/results')[ID+['scored']],on=ID,validate='1:1').query("market==@m").copy()
    p['mature_chosen']=p.extended_chosen&p.scored # diagnostic only, uses ex post coverage
    p.date=pd.to_datetime(p.date)
    original=c.src.R;ac=[];orders=[];paths=[];lifts=[];checks=[];sched=[];moves=[];monthly=[]
    ref=z.read('accounts').query('market==@m')
    refnav=z.source('prova/out/e_nav.csv.gz').query('market==@m')
    reforders=z.source('prova/out/e_eseguiti.csv.gz').query('market==@m')
    def half(rule,omit=()):
        tape=anchor.copy()
        dates=[]
        for r in p[p[rule+'_chosen']].itertuples():
            if r.date in omit:continue
            k=pk.days.get_loc(r.date);assert pk.q['events'][k] and r.date>=c.START
            j=pk.q['d'+str(1+r.slot)][0,k]
            assert pk.q['tickers'][j]==r.ticker and j<tape.shape[1]-2
            next_events=np.flatnonzero(pk.q['events'][k+1:])
            last=k+1+int(next_events[0]) if len(next_events) else len(tape)
            assert (pk.q['d'+str(1+r.slot)][0,k:last]==j).all()
            change=anchor[k:last,j]*.5
            tape[k:last,j]-=change;tape[k:last,-2]+=change
            if not omit and rule!='redo':
                moves.append(dict(market=m,date=r.date,ticker=r.ticker,rule=rule,initial=anchor[k,j],cash_add=change[0],
                                  next_plan=pk.days[last] if last<len(tape) else pd.NaT,days=last-k))
            if change.max()>0:dates.append(r.date)
        assert np.allclose(tape.sum(1),1) and tape.min()>=-1.e-12
        return tape,dates
    def log(res,rule,scenario='base',mode='C',omit=()):
        v=res['nav'];o=res['fills'];q=res['q'];key=rule+'_'+scenario+'_'+mode
        recon=c.reconcile(pd.DataFrame(q['O'],index=v.index,columns=q['tickers']),o,c.CASES[scenario][0])
        err=max(abs(recon['nav']-v))
        assert err<1.e-7
        sig=v.loc[c.START:];a=o[o.date>=c.START]
        met=c.summary(sig)
        reentry=int(res['book']['risk_trace'][v.index>=c.START,5].sum())
        if mode=='A':assert not a.kind.eq('STOP').any()
        if mode=='B':
            for stop in a[a.kind=='STOP'].itertuples():
                k=pk.days.get_loc(stop.date)
                events=pk.days[(pk.days>stop.date)&pk.q['events']]
                before=a[(a.date>stop.date)&(a.ticker==stop.ticker)&(a.notional>0)]
                if len(events):before=before[before.date<events[0]]
                assert before.empty
        u=ref[(ref.rule=='UNICA')&(ref.scenario==scenario)].iloc[0]
        if mode=='C' and rule in ('UNICA','F7'):
            old=refnav.query('arm==@rule and scenario==@scenario')
            assert list(old.date)==list(v.index.strftime('%Y-%m-%d'))
            diff=max(abs(v.values-old.nav.values));assert diff<2e-6
            match=reforders.query('arm==@rule and scenario==@scenario')[c.FILLS].reset_index(drop=True)
            match.date=pd.to_datetime(match.date)
            pd.testing.assert_frame_equal(match,o[c.FILLS].reset_index(drop=True),atol=1.e-7,rtol=0.)
            checks.append(dict(market=m,key=key,orders=len(o),max_error=diff))
        if not omit:
            paths.append(v.rename(key));orders.append(o[['date','ticker','kind','notional','fee']].assign(key=key))
            daily=sig.groupby(sig.index.to_period('M')).first()
            assert len(daily)==59
            for dt,x,y in zip(daily.index,daily.values,daily.values[1:]):
                monthly.append(dict(market=m,key=key,month=str(dt),log=np.log(y/x)))
        change=100*(met['cagr']-u.cagr) if mode=='C' else np.nan
        ac.append(dict(market=m,rule=rule,scenario=scenario,mode=mode,key=key,omit='|'.join(t.strftime('%Y-%m-%d') for t in omit),
                   orders=len(a),stops=(a.kind=='STOP').sum(),reentry=reentry,fees=a.fee.sum(),
                   annual_turnover=(a.notional.abs()/v.loc[a.date].values).sum()/met['years'],err=err,
                   delta_pp=change,dd_delta_pp=100*(met['maxdd']-u.maxdd) if mode=='C' else np.nan,**met))
        return met['final']
    with tempfile.TemporaryDirectory() as work:
        tmp=Path(work)
        for k in ('plans','project','macro.csv','inputs'):(tmp/k).symlink_to(original/k)
        (tmp/'corrette').mkdir()
        np.savez(tmp/'corrette'/f'{m}.npz',**z.carica(m))
        c.src.R=tmp
        ctrl=c.controls(m)[0]
        pk,anchor=ctrl['UNICA']
        # Check both slots separately even when no alert is raised.
        for r in p.itertuples():
            k=pk.days.get_loc(r.date);j=pk.q['d'+str(1+r.slot)][0,k]
            assert str(pk.q['tickers'][j])==r.ticker and pk.q['events'][k]
            sched.append(dict(market=m,date=r.date,ticker=r.ticker,target=anchor[k,j],slot=r.slot))
        new,active=half('extended')
        plans={**ctrl,'extended':(pk,new)}
        for rule in ['full','base','no_ung','mature']:
            plans[rule]=(pk,half(rule)[0])
        base={}
        for sc in c.CASES:
            for rule,(pack0,tape) in plans.items():
                res=c.run_native(pack0,tape,sc)
                log(res,rule,sc)
                if sc=='base':base[rule]=res['nav'].copy()
        print(m,'matched',len(checks),'native controls, active days',len(active),flush=True)
        for rule in ['UNICA','full','extended']:
            tape=plans[rule][1]
            test=counter(pk,tape,'C')
            assert max(abs(test['nav']-base[rule]))<1e-7
            for mode in ('A','B'):
                res=counter(pk,tape,mode)
                assert max(abs(res['nav'].loc[:'2021-12-31']-base[rule].loc[:'2021-12-31']))<1e-7
                log(res,rule,mode=mode)
        def drop(omit):
            t,_=half('extended',omit)
            res=c.run_native(pk,t,'base')
            assert max(abs(res['nav'].loc[:min(omit)]-base['extended'].loc[:min(omit)]))<1e-7
            return log(res,'extended',omit=omit)
        removal=[(drop([dt]),dt) for dt in active]
        if len(active)>1:drop([d for _,d in sorted(removal)[:3]])
        for dt in p.loc[p.saved,'date']:
            # For redo, omit identifies the single restored cut, not an excluded one.
            p['redo_chosen']=p.extended_chosen|(p.full_chosen&p.date.eq(dt))
            tape,_=half('redo')
            res=c.run_native(pk,tape,'base')
            assert max(abs(res['nav'].loc[:dt]-base['extended'].loc[:dt]))<1e-7
            log(res,'redo',omit=(dt,))
        c.src.R=original
    pack(pd.concat(paths,axis=1).rename_axis('date').reset_index(),'nav_'+m)
    pack(pd.concat(orders,ignore_index=True),'orders_'+m)
    return dict(accounts=ac,weights=sched,alerts=moves,controls=checks,months=monthly)
def main():
    with ProcessPoolExecutor(3) as worker:r=list(worker.map(one,M))
    for k in r[0]:write(sum([x[k] for x in r],[]),k)
    a=read('accounts')
    w=read('weights')
    pd.testing.assert_frame_equal(w,previous('et87/out/weights'))
    old=previous('et87/out/accounts')
    for tbl in [old,a]:
        assert len(tbl.query("rule=='full' and mode=='C' and omit.isna()"))==12
    cols=['market','scenario','cagr','final','maxdd','stops','orders','fees']
    pd.testing.assert_frame_equal(*[d.query("rule=='full' and mode=='C' and omit.isna()")[cols].reset_index(drop=True) for d in [a,old]],rtol=0.,atol=1.e-7)
    a=a[a.omit.isna()&a.scenario.eq('base')].set_index(['market','key'])
    effects=[]
    for m in M:
        for rule in ['full','extended']:
            def uplift(mode):
                return 100*(a.loc[m,rule+'_base_'+mode].log-a.loc[m,'UNICA_base_'+mode].log)
            no=uplift('A');defer=uplift('B');normal=uplift('C')
            effects.append(dict(market=m,rule=rule,no_stop=no,stopped_defer=defer,stop_increment=defer-no,reentry_increment=normal-defer,native=normal))
    write(effects,'effects')
    print(a[['cagr','maxdd','stops','reentry','delta_pp']].round(5).to_string())
if __name__=='__main__':main()
