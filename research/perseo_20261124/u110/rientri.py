"""Verifica delle tre ipotesi pubblicate nel protocollo Perseo U110."""
import argparse
from pathlib import Path
import pickle
import sys
import numpy as np
import pandas as pd
from prepara import work, project, market
import run as native
from selezione import rotations

BASE = 'U109'
RULES = (BASE,'RANGE','SUPERSTITE','RIPRESA_UTILI')
COSTS = ((15,0),(30,0),(15,1))
VANECK = 'IE00BMC38736'

def family_table(name):
    if name == 'TR':
        lookup = pd.read_csv(project/'u64/results/CATALOGO_TR.csv').set_index('isin')
    else:
        lookup = pd.read_csv(project/'u69/FAMIGLIE.csv').query('market==@name').set_index('ticker')
    labels = lookup.family.dropna().to_dict()
    labels.update(market.metadata(name).family.dropna().to_dict())
    return labels

def source_positions(m, families):
    name=m.name
    hist = pd.read_csv(project/f'u90/risultati/ORDINI_{name}.csv.gz',parse_dates=['date'])
    end=m.days[-1]
    hist = hist.query("method=='MOMENTUM_2020' and bps==15 and lag==0 and date<=@end").copy()
    hist['units'] = hist.signed_notional / hist.price
    net = hist.pivot_table(index='date',columns='ticker',values='units',aggfunc='sum',fill_value=0)
    held = net.cumsum().reindex(m.days, method='ffill').fillna(0)
    assert held.min().min()>-1e-7
    unique=[]
    for _, row in held.iterrows():
        tickers=row.index[row>1e-7]
        names={families.get(t,t) for t in tickers}
        unique.append(names.pop() if len(names)==1 else None)
    return np.array(unique,dtype=object)

def semiconductors(m):
    meta=market.metadata(m.name)
    dedicated=meta[['gruppo','motivo','family']].fillna('').apply(
        lambda c:c.str.contains('semicond',case=False)).any(axis=1)
    return np.isin(m.q['tickers'],meta.index[dedicated])

def bar_field(m,field):
    with np.load(work/'corrette'/f'{m.name}.npz') as raw:
        frame=pd.DataFrame(raw[field],index=pd.DatetimeIndex(raw['dates']),columns=raw['names'])
        return frame.reindex(index=m.days,columns=m.q['tickers']).to_numpy()

def profit_reentry(m,tape,sole,ticker_families):
    # Reconstitute the ordinary U93 weights only when profit suspension releases.
    q=m.q
    cash=len(q['tickers'])-2
    close=bar_field(m,'close')
    maxima=pd.DataFrame(close).shift(1).rolling(5,min_periods=5).max().to_numpy()
    breakout=close>maxima
    target=tape.copy()
    active=np.zeros(cash,dtype=bool)
    was_suspended=active.copy()
    was_eligible=np.zeros((len(target),cash),dtype=bool)
    weight=m.plans.quota_a_se_coppia.reindex(m.days,method='ffill').fillna(.5)
    for k in range(len(target)):
        a,b=q['d1'][0,k],q['d2'][0,k]
        raw=m.unmodified[k].copy()
        frozen=np.zeros(cash)
        if a<cash: frozen[a]+=0.5
        if b<cash: frozen[b]+=0.5
        suspended=(frozen>0)&(raw[:cash]==0)
        if k:
            matches=(ticker_families[:cash]==sole[k-1]) if sole[k-1] is not None else np.zeros(cash,dtype=bool)
            active &= suspended & matches
            active |= was_suspended & suspended & matches & breakout[k-1,:cash]
        was_suspended=suspended
        if not active.any(): continue
        was_eligible[k]=active
        raw[:cash][active]=frozen[active]
        raw[cash]-=frozen[active].sum()
        if min(raw[a],raw[b])>0:
            mass=raw[a]+raw[b]
            raw[a],raw[b]=weight.iloc[k]*mass,(1-weight.iloc[k])*mass
        assert np.isclose(raw.sum(),1) and raw.min()>-1e-10
        target[k]=raw
    return target,was_eligible

def controller(module,rule,m,q,lag,sole,ticker_families,high,low,tape,events):
    x=module.Inputs(q,market.BM[m.name])
    class Gate(module.Controller):
        def stop(self,k,t,fill,reference,mode):
            days=super().stop(k,t,fill,reference,mode)
            return 0 if rule=='SUPERSTITE' else days

        def availability(self,k,locked):
            pending=np.flatnonzero(~self.release)
            cap=super().availability(k,locked)
            j=k-1-self.lag
            if not len(pending) or j<1:
                return cap
            for t in pending:
                s=self.stop_day[t]
                if j<s or locked[t]:continue
                close=self.x.close[j,t]
                if not np.isfinite(close):continue
                before=cap[t]
                normal_signal=self.confirm(np.array([t]),j)[0]
                if rule=='RANGE':
                    if j>s and close>high[s,t]:
                        self.release[t]=True;cap[t]=1.
                    elif close<low[s,t] and cap[t]>0 and not normal_signal:
                        self.release[t]=False;cap[t]=0.
                elif sole[j] is not None:
                    if sole[j]==ticker_families[t] and close>self.x.close[j-1,t] and close>self.raw_stop[t]:
                        self.release[t]=True;cap[t]=1.
                    elif sole[j]!=ticker_families[t] and close<self.raw_stop[t] and cap[t]>0:
                        self.release[t]=False;cap[t]=0.
                if before!=cap[t] and tape[k,t]>0:
                    events.append((k,t))
            return cap
    return Gate('SHOCK_DEPTH',x,lag)

def replay(m,ordinary,mod,engine,case,fee,lag,stress,sole,families,high,low,profit):
    if case=='RIPRESA_UTILI': target,unlock=profit
    else: target=ordinary
    if stress:
        mask=semiconductors(m)
        target=target.copy()
        target[:,-2]+=target[:,mask].sum(axis=1)
        target[:,mask]=0.
    q,target=native.delayed(m.q,target) if lag else (m.q.copy(),target)
    changed=[]
    if case in ('RANGE','SUPERSTITE'):
        gate=controller(mod,case,m,q,lag,sole,families,high,low,target,changed)
    else:
        gate=native.new_controller(mod,m,q,False,lag)
    q['_reentry_controller']=gate
    orders=[];stops=[]
    book=engine(q,q['events'],policy='IMMEDIATE',risk_on=True,fee=0.,fast_stop=True,
        ordinary_alarm=False,lock_days=3,exposure_timing='PREVIOUS',stop_timing='PREVIOUS',
        broker=dict(initial=10000.,ticket=1.,impact=fee/10000),stop_friction=0.,
        event_log=stops,broker_log=orders,selection_hook=lambda k,*args:target[k].copy())
    nav,trade,err=native.equity_check(q,book,orders,stops,fee)
    if case=='RIPRESA_UTILI':
        changes=unlock.copy()
        if stress: changes[:,semiconductors(m)[:-2]]=False
        if lag: changes=np.vstack([np.zeros_like(changes[:1]),changes[:-1]])
        changed=list(zip(*np.where(changes)))
    return pd.Series(nav,index=m.days),trade,len(set(k for k,t in changed)),len(changed)

def run(name,inputs,out):
    out.mkdir(exist_ok=True,parents=True)
    label='INTRAMESE' if name=='TR' else 'SOSTITUTO'
    def read_old(file):
        table=pd.read_csv(project/f'u109/risultati/{file}_{name}.csv.gz',parse_dates=['date'])
        return table.loc[table.method.eq(label)]
    oldnav=read_old('nav')
    oldorders=read_old('ordini').query('bps==15 and lag==0')
    source_families=family_table(name)
    mod,engine=market.load_reentry(inputs)
    navs=[];logs=[];validation=[];counts=[]
    full={}
    for phase in ('full','prefix'):
        with (work/f'{name}_{phase}.pkl').open('rb') as handle:m,ordinary=pickle.load(handle)
        families=np.array([source_families.get(t,t) for t in m.q['tickers']],dtype=object)
        sole=source_positions(m,source_families)
        high,low=(bar_field(m,f) for f in ('high','low'))
        profit=profit_reentry(m,ordinary,sole,families)
        if phase=='full' and name=='TR':
            pd.DataFrame({'date':m.days,'VanEck_unico_chiusura':sole==source_families[VANECK]}).to_csv(out/'concentrazione_TR.csv',index=False)
        for stress in (False,True):
            for fee,lag in (COSTS if not stress else COSTS[:1]):
                for rule in RULES:
                    nav,orders,days_changed,legs_changed=replay(m,ordinary,mod,engine,rule,fee,lag,stress,sole,families,high,low,profit)
                    key=(rule,fee,lag,stress)
                    if phase=='prefix':
                        nn,oo=full[key]
                        delta=(nn.loc[nav.index]-nav).abs().max()
                        assert delta<2e-6,(key,delta)
                        pd.testing.assert_frame_equal(oo[oo.date<=nav.index[-1]].reset_index(drop=True),orders.reset_index(drop=True),atol=2e-6,rtol=1e-10)
                        validation.append((rule,fee,lag,stress,'prefisso',delta,len(orders)))
                        continue
                    full[key]=(nav,orders)
                    if rule==BASE and not stress:
                        ref=oldnav.query('bps==@fee and lag==@lag').set_index('date').nav
                        assert ref.index.equals(nav.index)
                        delta=(ref-nav).abs().max()
                        assert delta<2e-6,(key,delta)
                        if (fee,lag)==(15,0):
                            pd.testing.assert_frame_equal(oldorders[list(orders)].reset_index(drop=True),orders,atol=2e-6,rtol=1e-10)
                        validation.append((rule,fee,lag,stress,'U109',delta,len(orders)))
                    tags=dict(mercato=name,regola=rule,pb=fee,ritardo=lag,senza_chip=stress)
                    counts.append(dict(**tags,sedute_segnale=days_changed,gambe_seduta=legs_changed))
                    navs.append(nav.rename('nav').rename_axis('date').reset_index().assign(**tags))
                    if (fee,lag)==(15,0):logs.append(orders.assign(**tags))
                    print(name,rule,fee,lag,stress,round(100*native.metrics(nav,orders,m.plans.index)['cagr'],3),flush=True)
    pd.DataFrame(counts).to_csv(out/f'segnali_{name}.csv',index=False)
    pd.concat(navs).to_csv(out/f'nav_{name}.csv.gz',index=False)
    pd.concat(logs).to_csv(out/f'ordini_{name}.csv.gz',index=False)
    pd.DataFrame(validation,columns=['regola','pb','ritardo','senza_chip','verifica','errore_NAV','ordini']).to_csv(out/f'controlli_{name}.csv',index=False)

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('market')
    parser.add_argument('inputs',type=Path)
    parser.add_argument('output',type=Path)
    p=parser.parse_args()
    run(p.market,p.inputs,p.output)
