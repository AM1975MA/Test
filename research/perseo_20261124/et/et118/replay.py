"""Cross frozen prediction, acceptance, size and rapid-stop responses on D2."""
from model_s import *
import sys,inspect,gzip
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0,str(P/'et111'))
import book as lib
engine=lib.engine
def pack(data,name):
    b=gzip.compress(data.to_csv(index=False,float_format='%.17g').encode(),compresslevel=6,mtime=0)
    if len(b)>325000:
        h=len(data)//2;pack(data.iloc[:h],name+'_a');pack(data.iloc[h:],name+'_b')
    else:(OUT/(name+'.csv.gz')).write_bytes(b)
def unpack(n):
    return pd.concat([read(p) for p in sorted(OUT.glob(n+'*.csv.gz'))],ignore_index=True)
class Controlled(lib.Partial):
    def step(self,k,*state):
        self.session=k
        super().step(k,*state)
    def __bool__(self):return True
    def permit_stop(self):return self.stop_on or self.h.days[self.session]<engine.START
class Clock:
    def __init__(self,observer):self.obs=observer
    def __bool__(self):return self.obs.permit_stop()

# Reuse the exact D2 simulation with a date-aware switch. No modifications on disk to the engine.
src=inspect.getsource(engine.run_native)
assert src.count('fast_stop=True')==1
env=dict(engine.run_native.__globals__,equity_check=lib.check3,Clock=Clock)
exec(compile(src.replace('fast_stop=True','fast_stop=Clock(observer)'),'<ET118 rapid stops>', 'exec'),env)
run_clock=env['run_native']
def account(m):
    s=out('plans').query('market==@m')
    s.date=pd.to_datetime(s.date);s=s.set_index('date')
    names=out('scores').query('market==@m').set_index('date')
    old_n=lib.unpack('nav_'+m).set_index('date')
    old_o=lib.unpack('orders_'+m)
    stat=[];tapes=[];orders=[];acts=[];month=[];test=[]
    with lib.inputs(m) as (ctrl,h,_):
        init=None
        for rule in ALL:
            for flag in STOPS:
                key=rule+'_'+flag
                obs=Controlled(h,'base',s[rule].to_dict(),())
                obs.stop_on=flag=='on'
                result=run_clock(h.pk,h.ref,'base',obs)
                nav=result['nav'];o=result['fills'];q=result['q'];v=nav.loc[engine.START:]
                met=engine.summary(v)
                if init is None:init=nav.loc[:v.index[0]]
                pd.testing.assert_series_equal(init,nav.loc[:v.index[0]],check_names=False)
                px=pd.DataFrame(q['O'],index=nav.index,columns=q['tickers'])
                check=lib.reconcile3(px,o,15)
                err=float(np.max(abs(check['nav']-nav)))
                assert err<1e-7
                d=pd.DataFrame(obs.decisions);assert len(d)==58
                pd.testing.assert_series_equal(d.set_index('date').fraction,s[rule],check_names=False,check_dtype=False)
                if flag=='on' and rule in ['hold','dynamic']:
                    archive='UNICA_base' if rule=='hold' else 'dynamic_base'
                    assert list(old_n.index)==list(nav.index.strftime('%Y-%m-%d'))
                    diff=abs(old_n[archive].values-nav.values).max()
                    assert diff<1e-7
                    ref=old_o[old_o.key==archive][engine.FILLS].copy();ref.date=pd.to_datetime(ref.date)
                    pd.testing.assert_frame_equal(ref.reset_index(drop=True),o[engine.FILLS].reset_index(drop=True),
                          atol=1e-7,rtol=0.)
                    test.append(dict(market=m,rule=rule,nav_error=diff,orders=len(o)))
                # Actual periods of exposure under the same plan, ending at the next F7 event.
                qty=check['quantity'];a=o[o.date>=engine.START]
                if flag=='off':assert not a.kind.eq('STOP').any()
                actual=0
                for r in d[d.fraction>0].itertuples():
                    i=h.days.get_loc(r.date)
                    nxt=np.flatnonzero(h.events[i+1:]);j=(i+1+nxt[0]) if len(nxt) else len(nav)-1
                    plan=names.loc[r.date.strftime('%Y-%m-%d')]
                    idx=h.index[plan.challenger];n=qty[i:j,idx]
                    capital=n*px.iloc[i:j,idx].values/nav.iloc[i:j].values
                    days=int((n>1e-7).sum());actual+=int(days>0)
                    acts.append(dict(market=m,key=key,date=r.date,until=nav.index[j],days=days,
                                     fraction=r.fraction,open_weight=capital[0],mean_weight=capital.mean()))
                use=qty[nav.index>=engine.START]
                assert (use>1e-7).sum(1).max()<=(3 if ('half' in rule or rule=='dynamic') else 2)
                expo=(use*px.loc[engine.START:].values).sum(1)/v.values
                assert expo.min()>=-1e-7 and expo.max()<1.00001
                st=int(a.kind.eq('STOP').sum())
                stat.append(dict(market=m,rule=rule,stop=flag,key=key,proposed=int(d.fraction.gt(0).sum()),
                    actual=actual,orders=len(a),stops=st,reentries=int(result['book']['risk_trace'][nav.index>=engine.START,5].sum()),
                    fees=a.fee.sum(),annual_turnover=(a.notional.abs()/nav.loc[a.date].values).sum()/met['years'],
                    invested=expo.mean(),err=err,**met))
                boundary=v.groupby(v.index.to_period('M')).first()
                assert len(boundary)==59
                month.extend(dict(market=m,key=key,month=str(dt),log=x) for dt,x in zip(boundary.index,np.diff(np.log(boundary.values))))
                tapes.append(nav.rename(key));orders.append(o[engine.FILLS].assign(key=key))
                del result,check,qty,use,px
        assert all(t['stops']==0 for t in stat if t['stop']=='off')
    pack(pd.concat(tapes,axis=1).rename_axis('date').reset_index(),'nav_'+m)
    pack(pd.concat(orders,ignore_index=True),'orders_'+m)
    print(m,len(stat),'reconciled',flush=True)
    return stat,month,acts,test

if __name__=='__main__':
    with ProcessPoolExecutor(3) as pool:work=list(pool.map(account,M))
    a=pd.DataFrame(sum([p[0] for p in work],[]))
    for k in ['cagr','maxdd','annual_turnover']:
        ref=a[a.rule=='hold'].set_index(['market','stop'])[k]
        a['change_'+k]=[(getattr(t,k)-ref.loc[t.market,t.stop])*(1 if k=='annual_turnover' else 100) for t in a.itertuples()]
    write(a,'accounts')
    for j,name in enumerate(['months','activations','checks'],1):
        x=sum([p[j] for p in work],[])
        if name=='checks':write(x,name)
        else:pack(pd.DataFrame(x),name)
