"""Rebuild core plans in the U44 engine and refit its causal economic veto."""
from pathlib import Path
import inspect
from dataclasses import replace
from tempfile import NamedTemporaryFile
import sys
import warnings
import numpy as np
import pandas as pd
from quotes import PROJECT, START, END, build_bars, archive
from selection import MARKET_FACTOR, decide, scores

sys.path.insert(0,str(Path('u47_robustezza').resolve()))
from core47 import Study as ParentStudy, Recorder, extended_engine
from run45 import prepare_market, Predictor, RICH, known_gate, import_sources
sys.path.insert(0,str(Path('review_src/PERSEO_U37').resolve()))
from run37 import same_engine
from replica import Basket, correlations, singleton
from state_features import Features
from veto import DecisionInputs, MAX_HARM, WEAK_GATE
import ddfirst


class Study(ParentStudy):
    def __init__(self):
        # The parent constructor also opens historical P&L for old parity tests.
        # This version needs only the engine, never an old account or its orders.
        self.source,self.previous,self.run27,self.replay,self.stage=import_sources(Path('review_src').resolve())
        self.engine=extended_engine(self.previous.simulate)


def prepare_prices(market, dates, names, cache):
    path = cache/f'{market}_quotes.npz'
    names=np.asarray(names,dtype=str)
    if path.exists():
        with np.load(path) as a:
            try:
                cached=a['names']
            except ValueError as e:
                if 'Object arrays' not in str(e):
                    raise
            else:
                assert list(cached)==list(names)
                data = {k:pd.DataFrame(a[k],index=pd.DatetimeIndex(a['dates']), columns=names) for k in 'OCL'}
                assert data['O'].loc[START:].index.equals(dates)
                return data
    values = build_bars(market,dates,names)
    with NamedTemporaryFile(dir=cache,delete=False) as temp:
        target=Path(temp.name)
    try:
        with target.open('wb') as stream:
            np.savez_compressed(stream,dates=values['O'].index.to_numpy(),names=names,
                                **{k:v.to_numpy() for k,v in values.items()})
        target.replace(path)
    finally:
        target.unlink(missing_ok=True)
    return values


def calendar(market):
    state=Path('review_src/checkpoint/research/perseo_20261124/u24/inputs')/f'{market}_STATE.npz'
    with np.load(state) as frozen:
        history=pd.DatetimeIndex(frozen['dates'])
    if market=='TR':
        with archive('OLC108_ETF_EUR_UNIVERSO_AMPIO_20261115.zip') as z:
            tail=pd.read_csv(z.open('OLC108/data/prices/SXR8.DE.csv.gz'),compression='gzip',usecols=['date'])
    else:
        with archive('OLC100_20261112_SOURCE_FINAL.zip') as z:
            tail=pd.read_csv(z.open('quotes/'+market+'_'+MARKET_FACTOR[market]+'.csv'),usecols=['date'])
        if market=='EU':
            extra=pd.read_csv(next(Path('inputs').rglob('PERSEO_U56_OHLC_*.csv')),usecols=['date'])
        else:
            extra=pd.read_csv(Path('review_src/PERSEO_U35/new_quotes/MASSIVE_OHLC_USA.csv'),usecols=['date'])
        tail=pd.concat([tail,extra]).drop_duplicates().sort_values('date')
    days=pd.DatetimeIndex(tail.date)
    return history.append(days[(days>history[-1])&(days<=END)])


def gross_ladder(close, us, market):
    # Same U44 macro ladder, with exchange clocks enforced for US indicators in EUR markets.
    if market=='USA':
        return ddfirst.sync_c95_m75_gross(close)
    import types
    prior = us.index.searchsorted(close.index,side='left')-1
    macro = us.reindex(columns=['SPY','HYG','IEF']).iloc[np.maximum(prior,0)].copy()
    macro.index=close.index
    macro.loc[prior<0]=np.nan
    source = inspect.getsource(ddfirst.market_state)
    source = source.replace('spy=close["SPY"]','spy=macro["SPY"]').replace(
             'hygief=close["HYG"]/close["IEF"]','hygief=macro["HYG"]/macro["IEF"]')
    ns = dict(ddfirst.__dict__,macro=macro)
    exec(compile(source,'<aligned macro close>','exec'),ns)
    ladder = types.FunctionType(ddfirst.sync_c95_m75_gross.__code__,ns)
    return ladder(close)


def prep(market, study, cache, out, until=END):
    state = study.previous.state(market)
    names = pd.Index(state['tickers']); ids = names.get_indexer
    cash = len(names)-2
    assert all('_CASH_' in t for t in names[-2:])
    dates = calendar(market)
    bars = prepare_prices(market,dates,names[:-2].to_numpy(),cache)
    dates=dates[dates<=until]
    bars={k:v.loc[:until] for k,v in bars.items()}
    hist = bars['C']
    usa_names = study.previous.state('USA')['tickers'][:-2]
    us = hist if market=='USA' else prepare_prices('USA',calendar('USA'),usa_names,cache)['C']
    local = scores(market); us_scores = local if market=='USA' else scores('USA')
    us=us.loc[:until]
    local=local.loc[:until]; us_scores=us_scores.loc[:until]
    scope = pd.Series(True,index=hist.columns)
    rotations = dates[~dates.to_period('M').duplicated()]
    plans = [decide(d,market,hist,us,local,us_scores,scope) for d in rotations]
    cash_name = names[cash]
    q = {'tickers':names.to_numpy(),'dates':dates.to_numpy()}
    dlen=len(dates)
    for k in ('d1','d2','alt'):
        q[k]=np.full((1,dlen),-1,dtype=int)
    for k,v in [('weights',.5),('basew',.5),('margin',0.)]:
        q[k]=np.full((1,dlen),v)
    q['events']=dates.isin(rotations)
    # Stale levels may mark an existing position. Only a genuine reported open can execute.
    held_close = hist.ffill()
    for k in 'OCL':
        levels = bars[k].copy()
        if k in 'OL':
            levels=levels.fillna(held_close.shift())
        else:
            levels=held_close
        q[k]=np.column_stack([levels.loc[dates].fillna(1.).to_numpy(),np.ones((dlen,2))])
    q['observed']=np.column_stack([bars['O'].loc[dates].gt(0),np.ones((dlen,2),bool)])
    q['can_rank']=np.column_stack([hist.gt(0).shift(1,fill_value=False).loc[dates],np.zeros((dlen,2),bool)])
    q['low_observed']=np.column_stack([bars['L'].loc[dates].gt(0),np.ones((dlen,2),bool)])
    data = ddfirst.daily_execution_inputs(*[pd.DataFrame(q[k],index=dates,columns=names) for k in 'OLC'])
    for k in ('PC','gap','UH','SA'):
        q[k]=data[k]
    q['gap'][~q['observed']]=0
    q['ud1']=(q['gap'][:,:cash]<-.01).mean(1)
    q['uneg']=(q['gap'][:,:cash]<0).mean(1)
    # First open follows the warm-up close. The engine starts with no shares.
    prev = held_close.loc[held_close.index<START].iloc[-1].fillna(1.)
    q['PC'][0,:cash]=prev
    q['gross']=pd.Series(gross_ladder(hist,us,market),index=hist.index).loc[dates].to_numpy()
    q['g']=np.select([q['gross']==.75,q['gross']<=.251],[.945,.66],default=1.)
    q['stop_threshold']=np.full_like(q['O'],.055)
    q['rebound']=np.zeros_like(q['O'],bool) # U27 CORR70 uses only risk codes 0 and 1.
    raw=np.zeros_like(q['O']); spans=[]; ranked={}; seen=[]
    for ix,p in enumerate(plans):
        d=p['day']; left=dates.get_loc(d)
        right=dates.get_loc(rotations[ix+1]) if ix+1<len(plans) else dlen
        t=p['table']; legs=[names.get_loc(n) if n is not None else cash for n in p['pair']]
        win=p['base_reserve']; reserve=names.get_loc(win) if win is not None else cash
        sleeves=[]
        for j,leg in enumerate(legs):
            q['d'+str(j+1)][0,left:right]=leg
            sleeves.append(Basket((leg,reserve),(.5,.5)) if p['both_failed'] else singleton(leg))
        for sleeve in sleeves:
            for a,w in zip(sleeve.instruments,sleeve.weights):
                raw[left:right,a]+=.5*w
        spans.append((left,right,*sleeves))
        q['alt'][0,left:right]=reserve if reserve<cash else -1
        official = t.score.where(t.eligible).dropna().sort_values(ascending=False,kind='stable')
        head=official.head(10)
        if len(set(legs))==2 and max(legs)<cash and all(n in official for n in p['pair']):
            rivals=[n for n in head.index if n not in p['pair']][:8]
            if len(rivals)==8 and not official.nlargest(10,keep='all').duplicated().any():
                ranked[left]=p['score_date'],official.reindex(names).to_numpy(),ids([*p['pair'],*rivals])
        seen.append(t.rename_axis('ticker').reset_index().assign(date=d,known=p['known'],
                          score_date=p['score_date'],us_score_date=p['us_date']))
    assert np.allclose(raw.sum(1),1)
    candidates=pd.concat(seen)
    for year, rows in candidates.groupby(candidates.date.dt.year):
        rows.to_csv(out/f'CANDIDATI_{year}.csv.gz',index=False,float_format='%.10g',
                    compression={'method':'gzip','mtime':0})
    signal=same_engine(study.previous,study.stage,q,market,raw)
    daily_corr=correlations(q,spans,study.run27.leg_correlation(q))
    ctx=q,dates,signal,(daily_corr<.70).astype(int),MARKET_FACTOR[market]
    return ctx,ranked,plans,hist


def install_engine(study):
    original=study.engine
    def before_open(q,events,**kw):
        kw['stop_timing']='PREVIOUS'
        return original(q,events,**kw)
    study.engine=before_open
    if getattr(DecisionInputs,'_u76_symmetric_veto',False):
        return
    native_event=DecisionInputs.event
    def eligible_event(inputs,day,target,held):
        event=native_event(inputs,day,target,held)
        if event is None:
            return None
        permitted=held['q']['can_rank'][day]
        return replace(event,options=tuple(op for op in event.options if permitted[op.index]))
    DecisionInputs.event=eligible_event
    # Inherited benchmark exemption must not exempt a security selected competitively.
    src=inspect.getsource(Features.decision)
    import textwrap
    token=' or j==self.benchmark'
    assert src.count(token)==1
    ns=dict(Features.decision.__globals__)
    exec(compile(textwrap.dedent(src.replace(token,'')),'<symmetric veto>','exec'),ns)
    Features.decision=ns['decision']
    DecisionInputs._u76_symmetric_veto=True


def fit_core(study,market,ctx,ranked,out):
    marks=np.flatnonzero(ctx[0]['events'])
    fit_ranks={k:v for k,v in ranked.items() if k+5<len(ctx[1])}
    m=prepare_market(market,ctx,fit_ranks,[],marks,study.previous,study.replay,study.engine)
    m.inputs.scores=ranked
    fit=Predictor(m.items,m.truth)
    return m,fit


class LiveRecorder(Recorder):
    def __init__(self,m,fit):
        super().__init__(m,fit,0)
        self.layer.enabled=lambda k: known_gate(fit,self.inputs.dates[k])
        # Native Predictor enforces maturity < cutoff. choose() abstains during warmup.
        self.monthly={}
        self.votes=[]
        def choose(event,day):
            choice,weak,votes=fit.choose(event,day,RICH)
            if choice is not None:
                # The inherited max() otherwise resolves equal action values by input order.
                edge=next(e for op,e,h in votes if op is choice)
                tied=[op for op,e,h in votes if e==edge and h<MAX_HARM
                      and (op.name!='SWAP' or weak>=WEAK_GATE)]
                if len(tied)>1:
                    choice=None
            for op,edge,harm in votes:
                self.votes.append(dict(date=day,ticker=self.inputs.names[op.index],action=op.name,
                    expected=edge,harm=harm,weak=weak,selected=op is choice))
            return choice
        self.layer.chooser=choose

    def before(self,k,target,held):
        result=super().before(k,target,held)
        if held['e'][k]:
            valid=(held['lock_until']<k)&held['controller'].release&self.inputs.x.is_risky
            active=np.flatnonzero(result>1e-12)
            self.monthly[k]=[self.inputs.names[j] for j in active] if len(active)==2 and valid[active].all() else []
        return result
