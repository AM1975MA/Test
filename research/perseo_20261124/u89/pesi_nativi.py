"""Verifica per paniere: stop e rientri nativi, confronto momentum U83, costi e ritardo."""
from pathlib import Path
import argparse
import sys
import numpy as np
import pandas as pd
from archivi_u89 import OUT,PROJECT,BEGIN,bars,u75,metrics,save
from diagnosi import interval

class WeightRule:
    def __init__(self,tape,dates,names,calendar,mode,omit):
        self.base=tape;self.tape=tape.copy();self.dates=dates
        self.ids={str(t):i for i,t in enumerate(names)}
        self.calendar=calendar;self.mode=mode;self.omit=omit;self.pair=None
    def before(self,k,target,held):
        day=self.dates[k];w=self.base[k].copy()
        if day in self.calendar.index:
            p=self.calendar.loc[day]
            self.pair=None
            if day!=self.omit and pd.notna(p[self.mode]):
                self.pair=self.ids[p.a],self.ids[p.b],p[self.mode]
        if self.pair:
            a,b,first=self.pair
            if min(w[a],w[b])>1.e-10:
                total=w[a]+w[b]
                w[a]=total*(2/3 if first else 1/3);w[b]=total-w[a]
        self.tape[k]=w
        return w

def run(quotes,root,inputs,cache,market):
    op,cl=bars(quotes,market)
    night=np.log(op/cl.shift()).clip(-.1,.1)
    intra=np.log(cl/op).clip(-.1,.1)
    perday=night+intra
    p=pd.read_csv(PROJECT/'u75/SEGNALI.csv',parse_dates=['date']).query("market==@market and bps==15")[['date','a','b']]
    covered=pd.read_csv(OUT/'COPPIE_COPERTE.csv',parse_dates=['date']).query("market==@market")
    cal=p.merge(covered,on=['date','a','b'],how='left').set_index('date')
    cal['FATTORI']=np.where(cal.score_a.notna(),(cal.score_a>cal.score_b).astype(float),np.nan)
    cal['MOMENTO']=np.nan
    cal['MOMENTO_TUTTE']=np.nan
    for day,row in cal.loc[BEGIN:].dropna(subset=['a','b']).iterrows():
        if row.a not in perday or row.b not in perday:continue
        past=perday.loc[perday.index<day,[row.a,row.b]].tail(63).dropna()
        d=past.sum().iloc[0]-past.sum().iloc[1]
        if len(past)>=50 and abs(d)>1e-12:
            cal.at[day,'MOMENTO_TUTTE']=float(d>0)
            if pd.notna(row.score_a):cal.at[day,'MOMENTO']=float(d>0)
    sys.path.insert(0,str(PROJECT/'u88/flussi'))
    from motore import capture,core,apply_reserve
    st,ctx=capture(root,inputs,cache,market)
    import core47,storia
    q,dates,_,_,_,base=ctx; truth=u75(market)
    prices,plans=storia.rientro.read_inputs()
    frame=prices.query("market==@market and bps==15").set_index('date')
    local=plans.query("market==@market and bps==15")
    reserve=storia.rientro.books_for(frame,local,{'U75':{}})['U75'][['known','target','target_benchmark']]
    frozen={'U75':base};paths=[];orders=[];stats=[];bag={}; intervals=[]
    forms=cal.loc[BEGIN:].index
    for bps,lag in [(15,0),(30,0),(15,1),(30,1)]:
        for mode in ['U75','FATTORI','MOMENTO','MOMENTO_TUTTE']+(['SENZA_MESE_MIGLIORE'] if (bps,lag)==(15,0) else []):
            primary=(bps,lag)==(15,0)
            if primary and mode!='U75':
                omit=None
                if mode=='SENZA_MESE_MIGLIORE':
                    gross=pd.DataFrame(bag).loc[forms].pct_change()
                    end=(gross.FATTORI-gross.U75).idxmax()
                    omit=forms[forms.get_loc(end)-1]
                obs=WeightRule(base,dates,q['tickers'],cal,'FATTORI' if omit is not None else mode,omit)
            else:
                w=frozen[mode];obs=core47.FrozenCore(np.vstack([w[:1],w[:-1]]) if lag else w)
            result=core(st,ctx,market,obs,bps,lag)
            path,o=apply_reserve(market,ctx,result,truth.index,bps,reserve)
            if primary:
                if mode=='U75':np.testing.assert_allclose(path,truth,atol=2e-6,rtol=0.)
                else:frozen[mode]=obs.tape
                bag[mode]=path
            cg,dd=metrics(path.loc[BEGIN:]);tags=dict(method=mode,bps=bps,lag=lag)
            stats.append(dict(**tags,cagr=cg,maxdd=dd,excluded=omit if mode=='SENZA_MESE_MIGLIORE' else None))
            paths.append(path.rename('nav').rename_axis('date').reset_index().assign(**tags))
            orders.append(o.assign(**tags))
    daily=pd.DataFrame(bag)
    for strategy,control in [('FATTORI','U75'),('FATTORI','MOMENTO'),('MOMENTO','U75'),('MOMENTO_TUTTE','U75')]:
        g=daily.loc[forms].pct_change().dropna()
        diff=g[strategy]-g[control];low,high=interval(diff)
        intervals.append(dict(method=strategy,contro=control,months=len(diff),mean=diff.mean(),lo=low,hi=high))
    save(pd.DataFrame(stats),f'PESI_NATIVI_{market}.csv');save(pd.DataFrame(intervals),f'PESI_NATIVI_INTERVALLI_{market}.csv')
    save(daily.loc[BEGIN:].groupby(daily.loc[BEGIN:].index.year).apply(lambda g:g.iloc[-1]/g.iloc[0]-1).rename_axis('anno').reset_index(),f'PESI_ANNI_{market}.csv')
    save(pd.concat(paths),f'PESI_NATIVI_NAV_{market}.csv.gz');save(pd.concat(orders),f'PESI_NATIVI_ORDINI_{market}.csv.gz')

if __name__=='__main__':
    p=argparse.ArgumentParser()
    for arg in ['quotes','root','inputs','cache']:p.add_argument(arg,type=Path)
    p.add_argument('market',choices=['USA','EU','TR']);a=p.parse_args()
    run(*(x.resolve() for x in [a.quotes,a.root,a.inputs,a.cache]),a.market)
