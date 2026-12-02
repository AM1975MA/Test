"""Ricostruzione delle proposte native fino al 13 novembre 2026 e riserva U75 per titolo."""
from pathlib import Path
from unittest.mock import patch
import os, pickle, sys
import numpy as np
import pandas as pd
from esecuzione import PROJECT, HERE, OUT, Veto

def capture(root,inputs,cache,market):
    root,inputs,cache=map(Path,(root,inputs,cache))
    os.chdir(root)
    sys.path[:0]=[str(root/'u47_robustezza'),str(PROJECT/'u87_esecuzione')]
    import core47
    import estendi_usa_eu
    study=core47.Study()
    dest=cache/(market+'.pkl')
    if dest.exists():
        with dest.open('rb') as f:return study,pickle.load(f)
    if market=='TR':
        sys.path[:0]=[str(cache/'u48_ranking'),str(PROJECT/'u59'),str(PROJECT/'u55')]
        import run59
        import coda_tr
        coda_tr.prepare(inputs,cache)
        scores=pd.read_csv(PROJECT/'u59/results/SCORES_LOCAL_TR.csv.gz',parse_dates=['signal_date'],float_precision='round_trip')
        sources={'bars':inputs/'OLC100_20261112_SOURCE_FINAL.zip','overlap':inputs/'OLC100_CAPTURE_RECHECK_20261112.zip','pairs':inputs/'OLC100_FORWARD_TOP2_20261112_VERIFICATO.zip'}
        with np.load(cache/'TAIL_TR.npz') as data:tail=dict(data)
        m,fit,activation,*_=run59.read_sources(study,study.previous.state(market),tail,scores,sources,cache/'u19')
        record=core47.Recorder(m,fit,activation)
        study.run(m,core47.CASES[0],record)
        q,dates,signal,corr,benchmark=m.ctx
        info=(q,dates,signal,corr,benchmark,record.tape)
    else:
        saved={}
        native=study.engine
        replay=study.replay.simulate
        def capt_engine(state,events,**kw):
            observer=state.get('_decision_observer')
            if observer is not None and type(observer).__name__=='Policy':
                weights=np.zeros_like(state['C'])
                class Capture:
                    def before(self,k,target,held):
                        weights[k]=observer.before(k,target,held)
                        return weights[k].copy()
                saved['tape']=weights
                state=dict(state,_decision_observer=Capture())
            return native(state,events,**kw)
        def capt_call(previous,engine,q,signal,corr,name,case,controller,*args,**kw):
            if 'ctx' not in saved: saved['ctx']=(q,signal,corr)
            return replay(previous,engine,q,signal,corr,name,case,controller,*args,**kw)
        with patch.object(study,'engine',capt_engine),patch.object(study.replay,'simulate',capt_call):
            _,dates,_,_,_=estendi_usa_eu.contexts(market,study,inputs)
        q,signal,corr=saved['ctx']
        info=(q,dates,signal,corr,study.previous.BM[market],saved['tape'])
    with dest.open('wb') as f:pickle.dump(info,f,protocol=5)
    return study,info

def core(study,ctx,market,observer,bps,lag):
    import core47
    q,dates,signal,corr,benchmark,_=ctx
    controller=core47.reentry.Controller('SHOCK_DEPTH',core47.reentry.Inputs(q,benchmark),0)
    def execute(state,events,**kw):
        return study.engine(dict(state,_decision_observer=observer,_u47_overlay=None),events,**kw)
    _,book,_,stops,trades=study.replay.simulate(study.previous,execute,q,signal,corr,market,(bps,lag,0,0),controller)
    study.replay.check_orders(q,book,trades,stops)
    return book,stops,trades

def apply_reserve(market,ctx,core_result,baseline_dates,bps,reserve):
    import storia
    q,dates,_,_,_,_=ctx
    book,stops,trades=core_result
    n=len(baseline_dates)
    assert dates[:n].equals(baseline_dates)
    ids=np.asarray(q['tickers'],dtype=str)
    traded=pd.DataFrame(trades)
    field=traded[traded.kind.eq('REBALANCE')].groupby('index').cost_eur.sum().reindex(range(n),fill_value=0.).to_numpy()
    symbols=set(traded.ticker)|{storia.BENCH[market]}
    cols=np.flatnonzero(np.isin(ids,list(symbols)) & np.array(['CASH_' not in i for i in ids]))
    names=pd.Index(ids[cols])
    mapping={t:i for i,t in enumerate(names)}
    mark=q['O'][:n,cols].copy()
    units=10000*(book['primary_units'][:n,cols]+book['defensive_units'][:n,cols])
    fill=np.full_like(mark,np.nan)
    for s in stops:
        k=s['signal_index']; sym=s['ticker']
        if k>=n or sym not in mapping:continue
        j=mapping[sym];units[k,j]+=s['quantity']*10000
        fill[k,j]=s['fill_price']
    v=10000*book['ledger'][:n,0]
    weights=(units*np.where(np.isfinite(mark),mark,0))/(v-field)[:,None]
    days=pd.DataFrame({'regular':book['ledger'][:n,3].astype(bool)},index=baseline_dates)
    days.iloc[np.intersect1d(traded.loc[traded.kind.eq('REBALANCE'),'index'],np.arange(n)),0]=True
    days.iloc[-1,0]=False
    obs=q['observed'][:n,cols].astype(bool)
    # Terminal opening is a mark only.
    fill[-1,:]=np.nan
    with patch.object(storia,'FEE',bps/10000):
        nav,orders=storia.simulate(market,(days,names,mark,obs,weights,fill,None),reserve)
    return nav.nav, orders

def run(root,inputs,cache,market):
    import warnings
    warnings.filterwarnings('ignore',category=RuntimeWarning)
    warnings.filterwarnings('ignore',category=FutureWarning)
    study,ctx=capture(root,inputs,cache,market)
    import core47, storia
    q,dates,_,_,_,tape=ctx
    truth=pd.read_csv(PROJECT/'u87_esecuzione/NAV_STORIA.csv.gz',parse_dates=['date']).query("market==@market and method=='U75'").set_index('date').nav
    cand=pd.read_csv(PROJECT/f'u87_selezione/results/CANDIDATI_{market}.csv.gz',parse_dates=['date']).set_index(['date','ticker'])
    sig=pd.read_csv(OUT/'SEGNALI.csv',parse_dates=['date']).query('market==@market')
    prices,plans=storia.rientro.read_inputs()
    frame=prices.query('market==@market and bps==15').set_index('date')
    local=plans.query('market==@market and bps==15')
    reserve=storia.rientro.books_for(frame,local,{'U75':{}})['U75'][['known','target','target_benchmark']]
    frozen={'U75':tape}
    records=[];logs=[];navs=[];orders=[]
    for bps,lag in [(15,0),(30,0),(15,1),(30,1)]:
        for method in ['U75']+sorted(sig.method.unique()):
            standard=(bps,lag)==(15,0)
            if standard and method!='U75':
                handler=Veto(tape,q['tickers'],dates,cand,sig[sig.method==method])
            else:
                w=frozen[method];handler=core47.FrozenCore(np.vstack([w[:1],w[:-1]]) if lag else w)
            result=core(study,ctx,market,handler,bps,lag)
            path,order=apply_reserve(market,ctx,result,truth.index,bps,reserve)
            if standard:
                if method=='U75':
                    error=(path-truth).abs().max()
                    np.testing.assert_allclose(path,truth,rtol=2e-10,atol=2e-6)
                    print(market,'parità',error,flush=True)
                else:
                    frozen[method]=handler.executed_tape
                    logs.append(pd.DataFrame(handler.log).assign(market=market,method=method))
                navs.append(path.rename('nav').rename_axis('date').reset_index().assign(market=market,method=method))
                orders.append(order.assign(market=market,method=method))
            records.append(dict(market=market,method=method,bps=bps,lag=lag,orders=len(order),cagr=(path.iloc[-1]/path.iloc[0])**(365.2425/(path.index[-1]-path.index[0]).days)-1,maxdd=(path/path.cummax()-1).min()))
    for label,frame in [('NAV',pd.concat(navs)),('DECISIONI',pd.concat(logs)),('ORDINI',pd.concat(orders)),('STRESS',pd.DataFrame(records))]:
        frame.to_csv(OUT/f'{label}_{market}.csv.gz',index=False,float_format='%.15g',compression={'method':'gzip','mtime':0})

if __name__=='__main__':
    args=[Path(v).resolve() for v in sys.argv[2:5]]
    if sys.argv[1]=='prepare':capture(*args,sys.argv[5])
    else:run(*args,sys.argv[5])
