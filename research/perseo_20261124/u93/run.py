"""Replay development, freeze one eligible policy, then replay diagnostic and confirmation periods."""
import argparse
import json
from pathlib import Path
import pickle
import numpy as np
import pandas as pd
from market import CUT, LAST, MARKETS, OUT, load_reentry, macro, prepare
from policy import METHODS, build_tapes, new_controller
from stop_rules import STOP_METHODS, extended_engine, stop_distances

DEV_END=pd.Timestamp('2023-12-01')
CASES=((15,0,0),(30,0,0),(15,1,0),(30,1,0),(15,0,10))
PAIR='COPPIA_50'


def save(frame,path):
    compression={'method':'gzip','mtime':0} if path.suffix=='.gz' else None
    frame.to_csv(path,index=False,compression=compression,float_format='%.13g')


def delayed(q,tape):
    q=q.copy()
    cash=len(q['tickers'])-2
    for field,initial in [('d1',cash),('d2',cash),('weights',.5)]:
        q[field]=np.column_stack((np.full(1,initial),q[field][0,:-1][None,:]))
    for field,initial in [('events',False),('risk_mode',0),('g',1.),('cooldown_rule',0),('recovery',False)]:
        q[field]=np.r_[initial,q[field][:-1]]
    # These three enter the engine with its own one-day lag. One extra open makes it two.
    for field in ('gap','ud1','uneg'):
        q[field]=np.concatenate([np.zeros_like(q[field][:1]),q[field][:-1]])
    initial=np.zeros(tape.shape[1]);initial[cash]=1
    return q,np.vstack((initial,tape[:-1]))


def equity_check(q,book,trades,stops,bps):
    dates=pd.DatetimeIndex(q['dates'])
    names=pd.Index(q['tickers'])
    fills={(s['signal_index'],s['ticker']):s['fill_price'] for s in stops}
    change=np.zeros_like(q['O']);cashflow=np.zeros(len(dates))
    rows=[]
    for trade in trades:
        k=trade['index'];t=trade['ticker'];j=names.get_loc(t)
        x=trade['signed_notional_eur'];cost=trade['cost_eur']
        price=fills[k,t] if trade['kind']=='STOP' else q['O'][k,j]
        assert q['observed'][k,j] and ('CASH_' not in t)
        assert x<0 or j in (q['d1'][0,k],q['d2'][0,k]),(dates[k],t)
        assert np.isclose(cost,1+abs(x)*bps/10000,rtol=1e-12,atol=1e-9)
        change[k,j]+=x/price;cashflow[k]-=x+cost
        rows.append((dates[k],t,trade['kind'],price,x,cost))
    cash=10000+cashflow.cumsum()
    qty=change.cumsum(axis=0)
    if '_u93_reset' in q:
        k=q['_u93_reset']
        old=cash[k-1]+qty[k-1]@q['O'][k]
        cash[k:]=cash[k-1]*(10000/old)+cashflow[k:].cumsum()
        qty[k:]=qty[k-1]*(10000/old)+change[k:].cumsum(axis=0)
    equity=np.r_[10000.,cash[:-1]+(qty[:-1]*q['O'][1:]).sum(axis=1)]
    if '_u93_reset' in q:
        equity[q['_u93_reset']]=10000.
    reference=book['ledger'][:,0]*10000.
    err=np.max(abs(equity-reference))
    assert err<2e-5 and cash.min()>-2e-5 and qty.min()>-1e-6,(err,cash.min(),qty.min())
    orders=pd.DataFrame(rows,columns=['date','ticker','kind','price','notional','fee'])
    return equity,orders,err


def simulate(m,tape,method,bps,lag,slip,module,engine,reset=False):
    q,tape=delayed(m.q,tape) if lag else (m.q.copy(),tape)
    if reset:
        q['_u93_reset']=m.days.searchsorted(CUT)
    if method in ('VOL_STOP','STOP_COMBINATO'):
        distances=m.distances
        q['_u93_distance']=np.vstack((np.full(distances.shape[1],.055),distances[:-1])) if lag else distances
    q['_u93_entry']=method in ('INGRESSO','STOP_COMBINATO')
    controller=new_controller(module,m,q,method in ('RIENTRO','COMBINATO'),lag)
    q['_reentry_controller']=controller
    # Raw gap on stop day belongs to the event itself; SHOCK_DEPTH uses actual fill/previous close.
    trades=[];stops=[]
    book=engine(q,q['events'],policy='IMMEDIATE',risk_on=method!=PAIR,fee=0.,
            fast_stop=True,ordinary_alarm=False,lock_days=3,exposure_timing='PREVIOUS',stop_timing='PREVIOUS',
            broker=dict(initial=10000.,ticket=1.,impact=bps/10000),stop_friction=slip/10000,
            event_log=stops,broker_log=trades,selection_hook=lambda k,*args:tape[k].copy())
    nav,orders,err=equity_check(q,book,trades,stops,bps)
    audit=dict(max_nav_error=err,blocked=int(book['ledger'][:,11].sum()),
               reserve_changes=int((m.reserve.target!=1).sum()),half_instrument_days=controller.half_days)
    return pd.Series(nav,index=m.days),orders,audit


def metrics(nav,orders,calendar):
    years=(nav.index[-1]-nav.index[0]).days/365.2425
    o=orders[(orders.date>=nav.index[0])&(orders.date<nav.index[-1])]
    count=sum((calendar>=nav.index[0])&(calendar<=nav.index[-1]))-1
    return dict(start=nav.index[0],end=nav.index[-1],months=count,
                cagr=(nav.iloc[-1]/nav.iloc[0])**(1/years)-1,maxdd=(nav/nav.cummax()-1).min(),
                initial=nav.iloc[0],terminal=nav.iloc[-1],orders=len(o),stops=(o.kind=='STOP').sum(),
                fees=o.fee.sum(),annual_turnover=(o.notional.abs()/o.date.map(nav)).sum()/(2*years))


def run(args):
    stage=args.stage
    if stage=='all':
        assert (OUT/'selezione_stop.json').is_file()
        assert (OUT/'selezione.json').is_file(), 'Run development and freeze first.'
    out=args.work
    out.mkdir(parents=True,exist_ok=True)
    market=args.market
    cohort='dev' if stage=='devstop' else stage
    path=out/(market+cohort+'.pkl')
    if not path.is_file():
        m=prepare(market,args.bars,macro(args.inputs,args.bars),DEV_END if cohort=='dev' else LAST)
        tapes,signals=build_tapes(m)
        with path.open('wb') as f:pickle.dump((m,tapes,signals),f,protocol=5)
    else:
        with path.open('rb') as f:m,tapes,signals=pickle.load(f)
    # This historical universe never activates the U75 external reserve. Fail on other input.
    assert m.reserve.target.eq(1).all() and m.reserve.target_benchmark.eq(0).all()
    assert (signals.known<signals.date).all()
    module,engine=load_reentry(args.reentry)
    alternate=extended_engine(module)
    m.distances=stop_distances(m)
    eq=np.zeros_like(m.unmodified)
    for k,(a,b) in enumerate(zip(m.q['d1'][0],m.q['d2'][0])):
        eq[k,a]+=.5;eq[k,b]+=.5
    tapes[PAIR]=eq
    navs=[];orders_all=[];stats=[];audits=[];months=[]
    methods=(*METHODS,PAIR) if stage=='dev' else (('CONTROLLO',*STOP_METHODS) if stage=='devstop' else (*METHODS,*STOP_METHODS,PAIR))
    for bps,lag,slip in (CASES[:2] if cohort=='dev' else CASES):
        for method in methods:
            adapted=method in STOP_METHODS or stage=='devstop'
            nav,orders,audit=simulate(m,tapes.get(method,tapes['CONTROLLO']),method,bps,lag,slip,module,alternate if adapted else engine)
            tags=dict(market=market,method=method,bps=bps,lag=lag,slip=slip)
            audits.append({**tags,**audit})
            navs.append(nav.rename('nav').rename_axis('date').reset_index().assign(**tags))
            if (bps,lag,slip)==(15,0,0):
                orders_all.append(orders.assign(**tags))
            phases={'dev':nav.loc[:DEV_END]}
            if stage=='all':
                phases.update(full=nav,confirm=nav.loc[CUT:])
            for phase,s in phases.items():
                stats.append(dict(**tags,phase=phase,**metrics(s,orders,m.plans.index)))
            ends=nav.loc[m.plans.index]
            monthly=pd.DataFrame({'date':ends.index[:-1],'end':ends.index[1:],'net':ends.values[1:]/ends.values[:-1]-1})
            months.append(monthly.assign(**tags))
    for label,frame in [('metriche',pd.DataFrame(stats)),('nav',pd.concat(navs)),('audit',pd.DataFrame(audits)),
                        ('ordini',pd.concat(orders_all)),('mensili',pd.concat(months)),('segnali',signals)]:
        save(frame,out/f'{label}_{stage}_{market}.csv.gz')


def freeze(work,stop=False):
    suffix="_stop" if stop else ""
    group="devstop" if stop else "dev"
    s=pd.concat([pd.read_csv(work/f'metriche_{group}_{m}.csv.gz') for m in MARKETS])
    keys=['market','bps']
    base=s[s.method=='CONTROLLO'][keys+['cagr','maxdd']]
    diff=s[~s.method.isin(['CONTROLLO',PAIR])].merge(base,on=keys,suffixes=('','_base'))
    diff['delta_cagr']=diff.cagr-diff.cagr_base
    diff['delta_dd']=diff.maxdd-diff.maxdd_base
    rows=[]
    for name,g in diff.groupby('method'):
        reg=g[g.bps==15];stress=g[g.bps==30]
        eligible=(reg.delta_cagr.min()>0 and reg.delta_dd.min()>=-.01 and stress.delta_cagr.min()>0)
        rows.append(dict(method=name,min_delta_cagr=reg.delta_cagr.min(),min_delta_dd=reg.delta_dd.min(),
                         min_delta_cagr_30=stress.delta_cagr.min(),eligible=bool(eligible)))
    ranks=pd.DataFrame(rows).sort_values('min_delta_cagr',ascending=False)
    names=ranks.loc[ranks.eligible,'method']
    choice=names.iloc[0] if len(names) else 'CONTROLLO'
    save(diff,OUT/f'sviluppo{suffix}.csv')
    save(ranks,OUT/f'ammissione{suffix}.csv')
    (OUT/f'selezione{suffix}.json').write_text(json.dumps(dict(choice=choice,end='2023-12-01',cycles=47,
        protocol_commit='25752c9b2985f8fe211f190ba4198ad3c9739d4d' if stop else '4e7d91af27058da22086d2cfca7cd52c91176794'),indent=2)+'\n')
    print(ranks.to_string(index=False),choice)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('stage',choices=('dev','devstop','all','freeze','freezestop'));p.add_argument('market',nargs='?',choices=MARKETS)
    for key in ('work','bars','inputs','reentry'):p.add_argument('--'+key,type=Path,required=key=='work')
    a=p.parse_args()
    if a.stage.startswith('freeze'):freeze(a.work,a.stage=='freezestop')
    else:run(a)
