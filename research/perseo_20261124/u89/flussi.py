"""Correzione continua del rango della seconda posizione USA. Replay nativo U75."""
from pathlib import Path
import argparse
import sys
import numpy as np
import pandas as pd
from archivi_u89 import PROJECT, OUT, bars, ranks, u75, metrics, save

def plan(quote_cache):
    historical=ranks('USA')
    scored=pd.read_csv(PROJECT/'u88/flussi/risultati/PUNTEGGI.csv.gz',parse_dates=['date'])
    scored=scored.query("market=='USA' and method=='EMITTENTE_M2'")
    base=pd.read_csv(PROJECT/'u88/flussi/risultati/SEGNALI.csv',parse_dates=['date']).query("market=='USA' and method=='EMITTENTE_M2'")
    op,_=bars(quote_cache,'USA')
    days=list(base.date)
    decision=[]; diagnostic=[]; predictions=[]
    for i,rec in enumerate(base.itertuples()):
        universe=historical[historical.date==rec.date].sort_values(['rank','ticker'])
        by_family=universe.drop_duplicates('family').set_index('family')
        n=len(by_family)
        local=(1-(by_family['rank'].rank(method='min')-1)/max(1,n-1)).rename('local')
        raw=scored[scored.date==rec.date].drop_duplicates('family').set_index('family').pressure
        flow=(raw.rank(pct=True)-.5).rename('flow')
        g=universe.join(local,on='family').join(flow,on='family').dropna(subset=['flow']).set_index('ticker')
        g['corrected']=g.local-.05*g.flow
        if not g.empty:
            predictions.append(g.reset_index()[['date','ticker','family','local','flow','corrected']])
        for h in (1,3):
            if i+h>=len(days):continue
            families=g.sort_values('rank').drop_duplicates('family')
            y=(op.loc[days[i+h]]/op.loc[rec.date]-1).reindex(families.index)
            if len(y)>=10 and y.notna().all():
                diagnostic.append(dict(date=rec.date,horizon=h,n=len(y),baseline=families.local.corr(y,method='spearman'),flow=families.corrected.corr(y,method='spearman')))
        selected=rec.b; why='B_assente_o_non_coperta'
        if rec.covered and pd.notna(rec.a) and rec.b in g.index:
            a=universe[universe.ticker==rec.a]
            if len(a) and a.cluster.iloc[0]>=0:
                b=g.loc[rec.b]
                candidates=g[(g.local<b.local)&(g.corrected>b.corrected)&(g.cluster>=0)&
                             (g.cluster!=a.cluster.iloc[0])&(~g.family.isin([b.family,a.family.iloc[0]]))]
                why='nessun_sorpasso'
                if len(candidates):
                    selected=candidates.sort_values(['corrected','rank','ticker'],ascending=[False,True,True]).index[0]
                    why='sorpasso'
        decision.append(dict(date=rec.date,a=rec.a,b=rec.b,selected=selected,status=why,covered=rec.covered))
    save(pd.concat(predictions),'PUNTEGGI_FLUSSI.csv.gz')
    save(pd.DataFrame(diagnostic),'RANGO_FLUSSI.csv')
    return pd.DataFrame(decision).set_index('date')

class Replacement:
    def __init__(self,tape,names,dates,choices):
        self.base=tape; self.tape=tape.copy(); self.ids={str(t):i for i,t in enumerate(names)}
        self.dates=dates; self.choices=choices; self.swap=None; self.events=[]
    def before(self,k,target,held):
        weights=self.base[k].copy()
        day=self.dates[k]
        if day in self.choices.index:
            p=self.choices.loc[day]; self.swap=None
            if p.status=='sorpasso':
                a,b,t=(self.ids[x] for x in [p.a,p.b,p.selected])
                if min(weights[a],weights[b])>1e-12 and weights[t]<1e-12 and held['lock_until'][t]<k:
                    self.swap=(b,t)
                    self.events.append(day)
        if self.swap:
            b,t=self.swap
            weights[t]+=weights[b];weights[b]=0
        self.tape[k]=weights
        return weights

def run(quotes,root,inputs,cache):
    options=plan(quotes)
    sys.path.insert(0,str(PROJECT/'u88/flussi'))
    from motore import capture,core,apply_reserve
    st,ctx=capture(root,inputs,cache,'USA')
    import core47,storia
    q,dates,_,_,_,base=ctx
    truth=u75('USA')
    prices,plans=storia.rientro.read_inputs()
    frame=prices.query("market=='USA' and bps==15").set_index('date')
    local=plans.query("market=='USA' and bps==15")
    reserve=storia.rientro.books_for(frame,local,{'U75':{}})['U75'][['known','target','target_benchmark']]
    records=[]; accounts=[]; orders=[]
    for bps,lag in [(15,0),(30,0),(15,1),(30,1)]:
        for name in ['U75','FLUSSO']:
            if (bps,lag,name)==(15,0,'FLUSSO'):
                ob=Replacement(base,q['tickers'],dates,options)
            else:
                w=base if name=='U75' else frozen
                ob=core47.FrozenCore(np.vstack([w[:1],w[:-1]]) if lag else w)
            result=core(st,ctx,'USA',ob,bps,lag)
            path,trades=apply_reserve('USA',ctx,result,truth.index,bps,reserve)
            if (bps,lag)==(15,0):
                if name=='U75':np.testing.assert_allclose(path,truth,atol=2e-6,rtol=0.)
                else:
                    frozen=ob.tape
                    options['applicato']=options.index.isin(ob.events)
                    save(options.reset_index(),'DECISIONI_FLUSSI.csv')
            orders.append(trades.assign(method=name,bps=bps,lag=lag))
            accounts.append(path.rename('nav').rename_axis('date').reset_index().assign(method=name,bps=bps,lag=lag))
            cg,dd=metrics(path)
            records.append(dict(method=name,bps=bps,lag=lag,cagr=cg,maxdd=dd,orders=len(trades)))
    save(pd.concat(orders),'ORDINI_FLUSSI.csv.gz')
    save(pd.concat(accounts),'NAV_FLUSSI.csv.gz');save(pd.DataFrame(records),'SINTESI_FLUSSI.csv')

if __name__=='__main__':
    p=argparse.ArgumentParser()
    for name in ['quotes','root','inputs','cache']:p.add_argument(name,type=Path)
    a=p.parse_args()
    run(*(x.resolve() for x in [a.quotes,a.root,a.inputs,a.cache]))
