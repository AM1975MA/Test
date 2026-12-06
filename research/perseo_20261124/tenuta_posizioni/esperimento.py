import argparse
from pathlib import Path
import numpy as np
import pandas as pd
from dati import OUT,MARKETS,FEATURES,PROJECT,inputs,reviews,expand,market,native,rotations
from motore import checkpoint_engine,raw,move

def build(name,phase):
    m,t,b=inputs(name,phase)
    reviews_table=reviews(name,m,t,b)
    m,t=expand(m,t,b,reviews_table)
    return m,t,reviews_table

def prepare(name,phase,sources):
    m,t,tab=build(name,phase)
    module,original=market.load_reentry(sources)
    engine=checkpoint_engine(module)
    q=m.q.copy();q['_review_dates']=set(tab.k);q['_checkpoints']={}
    features=module.Inputs(q,market.BM[name])
    def control():return module.Controller('SHOCK_DEPTH',features)
    book=raw(q,engine,lambda k,*args:t[k].copy(),15,control())
    nav=book['ledger'][:,0]*10000
    ticks=pd.Index(q['tickers']);cash=len(ticks)-2
    base_q=m.q.copy()
    tag='INTRAMESE' if name=='TR' else 'SOSTITUTO'
    published=pd.read_csv(PROJECT/f'u109/risultati/nav_{name}.csv.gz',parse_dates=['date']).query('method==@tag and bps==15 and lag==0').set_index('date').nav
    np.testing.assert_allclose(nav,published.loc[m.days],rtol=0,atol=2e-6)
    labels=[];verified=set()
    for r in tab.itertuples():
        k=r.k;stop=r.stop;old=ticks.get_loc(r.ticker)
        checkpoint=q['_checkpoints'][k]
        if checkpoint[0][0][old]<=1e-12:continue
        for action,ticker in [('CASSA',ticks[cash]),('RIF',r.bench)]:
            if not ticker:continue
            dest=ticks.get_loc(ticker)
            target=move(t[k:stop].T,old,dest).T
            def hook(d,*args):
                return target[d-k].copy() if k<=d<stop else t[d].copy()
            delta=np.nan
            if pd.notna(r.evaldate):
                end=stop+1
                fork=dict(base_q,_start=k,_end=end,_snapshot=checkpoint)
                keep=raw(fork,engine,lambda day,*args:t[day].copy(),15,control())
                assert abs(keep-nav[end])<2e-6
                value=raw(fork,engine,hook,15,control())
                delta=np.log(value/keep)
                # Independent replay from inception on a subset of dates.
                if (action,m.days[k].year) not in verified:
                    check=raw(base_q.copy(),original,hook,15,control())['ledger'][end,0]*10000
                    assert abs(check-value)<2e-6
                    verified.add((action,m.days[k].year))
            labels.append(dict(market=name,start=r.start,end=r.end,evaldate=r.evaldate,ticker=r.ticker,
                        leg=r.leg,action=action,dest=ticker,weight=r.weight,peers=r.peers,
                        **{f:getattr(r,f) for f in FEATURES},delta=delta))
    pd.DataFrame(labels).to_csv(OUT/f'episodi_{phase}_{name}.csv',index=False)
    print(name,phase,len(labels),'check indipendenti',len(verified),flush=True)

def learn(phase):
    d=pd.concat([pd.read_csv(OUT/f'episodi_{phase}_{n}.csv',parse_dates=['start','end','evaldate']) for n in MARKETS],ignore_index=True)
    d['month']=d.start.dt.to_period('M').astype(str)
    d['pred']=np.nan;d['se']=np.nan;d['score']=np.nan;d['months']=0
    for action,part in d.groupby('action'):
        for day,ix in part.groupby('start').groups.items():
            past=part[part.evaldate.lt(day)&part.delta.notna()]
            count=past.month.nunique();d.loc[ix,'months']=count
            if count<24:continue
            assert past.evaldate.max()<day
            x=np.column_stack([np.ones(len(past)),past[FEATURES].to_numpy()])
            y=past.delta.to_numpy()/past.weight.to_numpy()
            w=1/past.groupby('month').month.transform('size').to_numpy()
            inv=np.linalg.inv((x.T*w)@x+np.diag([0,1,1,1]))
            beta=inv@(x.T@(w*y))
            scores=x*(w*(y-x@beta))[:,None]
            sums=pd.DataFrame(scores).groupby(past.month.to_numpy()).sum().to_numpy()
            cov=inv@(sums.T@sums)@inv*count/(count-1)
            test=np.column_stack([np.ones(len(ix)),d.loc[ix,FEATURES].to_numpy()])
            pred=test@beta
            se=np.sqrt(np.maximum(0,(test@cov*test).sum(axis=1)))
            d.loc[ix,['pred','se','score']]=np.column_stack([pred,se,(pred-se)*d.loc[ix,'weight'].to_numpy()])
    d.to_csv(OUT/f'previsioni_{phase}.csv',index=False)

def simulate_rule(m,tape,forecasts,rule,fee,lag,module,engine):
    ticks=pd.Index(m.q['tickers']);pre=m.q.copy()
    q,targets=native.delayed(pre,tape) if lag else (pre,tape)
    for f in ('d1','d2'):q[f]=q[f].copy()
    targets=targets.copy()
    selected=forecasts[forecasts.score.gt(0)]
    if rule!='ENTRAMBI':selected=selected[selected.action.eq(rule)]
    choices={}
    for day,rows in selected.groupby('start'):
        k=m.days.get_loc(day)+lag
        if k>=len(m.days):continue
        choices[k]=rows.sort_values(['score','leg','action'],ascending=[False,True,True]).to_dict('records')
    prev=None;log=[]
    def hook(k,p,units,pc,locks,cooldown,forced):
        nonlocal prev
        continuation=prev if prev is not None and k==prev['expiry'] else None
        if prev is not None and k>=prev['expiry']:prev=None
        if k in choices:
            for r in choices[k]:
                j=ticks.get_loc(r['ticker']);loc=r['leg'];dst=ticks.get_loc(r['dest'])
                if q[['d1','d2'][loc]][0,k]!=j or targets[k,j]<=1e-12:continue
                carry=continuation is not None and continuation['old']==j and continuation['leg']==loc
                if units[j]<=1e-12 and not carry:continue
                end=min(m.days.get_loc(r['end'])+lag,len(m.days))
                prev=dict(old=j,dest=dst,leg=loc,expiry=end)
                log.append(dict(start=r['start'],execution=m.days[k],end=r['end'],ticker=r['ticker'],
                    action=r['action'],dest=r['dest'],score=r['score'],delta=r['delta'],live_held=bool(units[j]>1e-12)))
                break
        if prev:
            key=['d1','d2'][prev['leg']]
            assert q[key][0,k]==prev['old']
            targets[k]=move(targets[k],prev['old'],prev['dest'])
            q[key][0,k]=prev['dest']
        return targets[k].copy()
    controller=native.new_controller(module,m,q,False,lag)
    trades=[];stops=[]
    book=raw(q,engine,hook,fee,controller,trades,stops)
    nav,orders,err=native.equity_check(q,book,trades,stops,fee)
    # Re-execute with the complete recorded target and ordinary native engine, with the
    # already-delayed inputs and a controller that preserves its real observation lag.
    verify_q=q.copy();controller2=native.new_controller(module,m,verify_q,False,lag)
    t2=[];s2=[]
    replay=raw(verify_q,engine,lambda k,*args:targets[k].copy(),fee,controller2,t2,s2)
    nv,od,_=native.equity_check(verify_q,replay,t2,s2,fee)
    np.testing.assert_allclose(nv,nav,atol=2e-6,rtol=0)
    pd.testing.assert_frame_equal(orders,od,atol=2e-6,rtol=1e-10)
    return pd.Series(nav,index=m.days),orders,pd.DataFrame(log),err

def replay(name,sources):
    mod,engine=market.load_reentry(sources)
    navs=[];logs=[];acts=[];stats=[];verification=[];full={}
    tag='INTRAMESE' if name=='TR' else 'SOSTITUTO'
    published=pd.read_csv(PROJECT/f'u109/risultati/nav_{name}.csv.gz',parse_dates=['date']).query('method==@tag')
    puborders=pd.read_csv(PROJECT/f'u109/risultati/ordini_{name}.csv.gz',parse_dates=['date']).query('method==@tag and bps==15 and lag==0')
    for phase in ('full','prefix'):
        m,t,_=build(name,phase)
        f=pd.read_csv(OUT/f'previsioni_{phase}.csv',parse_dates=['start','end','evaldate'])
        f=f[f.market.eq(name)]
        if phase=='full':saved=f.copy()
        else:
            fields=['start','ticker','action','dest','weight',*FEATURES,'pred','se','score']
            ff=saved[saved.start.isin(f.start)][fields].reset_index(drop=True)
            pd.testing.assert_frame_equal(ff,f[fields].reset_index(drop=True),atol=1e-10,rtol=1e-9)
            # Outcomes mature only at evaluation. Recompute the labels on the shortened tape.
            key=['start','ticker','action']
            early=f[f.evaldate.notna() & f.delta.notna()].set_index(key)
            np.testing.assert_allclose(early.delta,saved.set_index(key).loc[early.index,'delta'],atol=1e-10,rtol=0)
        for rule in ('U109','CASSA','RIF','ENTRAMBI'):
            for fee,lag in [(15,0),(30,0),(15,1)]:
                nav,orders,actions,err=simulate_rule(m,t,f,rule,fee,lag,mod,engine)
                key=(rule,fee,lag);tags=dict(market=name,rule=rule,fee=fee,lag=lag)
                if phase=='prefix':
                    other_nav,other_orders,other_actions=full[key]
                    diff=(other_nav.loc[nav.index]-nav).abs().max()
                    np.testing.assert_allclose(other_nav.loc[nav.index],nav,rtol=0,atol=2e-6)
                    pd.testing.assert_frame_equal(other_orders[other_orders.date<m.days[-1]].reset_index(drop=True),orders.reset_index(drop=True),atol=2e-6,rtol=1e-10)
                    fields=['execution','ticker','dest','action']
                    if len(actions) or len(other_actions):
                        aa=other_actions.reindex(columns=fields)
                        pd.testing.assert_frame_equal(aa[aa.execution<m.days[-1]].reset_index(drop=True),
                            actions.reindex(columns=fields).reset_index(drop=True),check_dtype=False)
                    verification.append(dict(**tags,test='prefisso',error=diff))
                    continue
                full[key]=(nav,orders,actions)
                if rule=='U109':
                    old=published.query('bps==@fee and lag==@lag').set_index('date').nav
                    np.testing.assert_allclose(old,nav,atol=2e-6,rtol=0)
                    assert old.index.equals(nav.index)
                    if fee==15 and not lag:
                        pd.testing.assert_frame_equal(orders,puborders[list(orders)].reset_index(drop=True),atol=2e-6,rtol=1e-10)
                    verification.append(dict(**tags,test='archivio',error=(old-nav).abs().max()))
                verification.append(dict(**tags,test='riconciliazione',error=err))
                navs.append(nav.rename('nav').rename_axis('date').reset_index().assign(**tags))
                if fee==15 and lag==0:logs.append(orders.assign(**tags))
                if len(actions):acts.append(actions.assign(**tags))
                clock=rotations('selezione_regionale.csv',name).index
                pivot=clock[clock.year==2024][0]
                for label,s in [('full',nav),('pre24',nav.loc[:pivot]),('dal24',nav.loc[pivot:])]:
                    stats.append(dict(**tags,period=label,**native.metrics(s,orders,clock)))
                lr=np.log(nav.loc[clock].to_numpy()[1:]/nav.loc[clock].to_numpy()[:-1])
                mask=clock[:-1].year!=2025
                years=(clock[1:]-clock[:-1]).days.to_numpy()[mask].sum()/365.2425
                stats.append(dict(**tags,period='senza2025',cagr=np.expm1(lr[mask].sum()/years)))
    pd.concat(navs).to_csv(OUT/f'nav_{name}.csv.gz',index=False)
    pd.concat(logs).to_csv(OUT/f'ordini_{name}.csv.gz',index=False)
    (pd.concat(acts) if acts else pd.DataFrame(columns=['start','execution','end','ticker','action','dest','score','delta','live_held','market','rule','fee','lag'])).to_csv(OUT/f'azioni_{name}.csv',index=False)
    pd.DataFrame(stats).to_csv(OUT/f'metriche_{name}.csv',index=False)
    pd.DataFrame(verification).to_csv(OUT/f'controlli_{name}.csv',index=False)

if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('stage',choices=['prepare','fit','replay'])
    a.add_argument('--market',choices=MARKETS)
    a.add_argument('--inputs',type=Path)
    p=a.parse_args()
    if p.stage=='prepare':
        for phase in ('full','prefix'):prepare(p.market,phase,p.inputs)
    elif p.stage=='fit':
        for phase in ('full','prefix'):learn(phase)
    else:replay(p.market,p.inputs)
