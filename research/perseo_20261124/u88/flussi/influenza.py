"""Diagnosi USA a posteriori: rimuove un singolo veto per volta e ricalcola l'intero conto."""
from pathlib import Path
import sys
import numpy as np
import pandas as pd
from esecuzione import OUT, PROJECT, Veto
from motore import capture, core, apply_reserve

def run(root,inputs,cache):
    market='USA'
    study,ctx=capture(root,inputs,cache,market)
    import storia
    q,dates,_,_,_,tape=ctx
    decisions=pd.read_csv(OUT/'DECISIONI.csv',parse_dates=['date'])
    events=decisions.query("market=='USA' and method=='EMITTENTE_M2' and status=='veto'")
    scores=pd.read_csv(OUT/'SEGNALI.csv',parse_dates=['date']).query("market=='USA' and method=='EMITTENTE_M2'")
    old=pd.read_csv(OUT/'NAV.csv.gz',parse_dates=['date']).query("market=='USA' and method=='U75'").set_index('date').nav
    cand=pd.read_csv(PROJECT/'u87_selezione/results/CANDIDATI_USA.csv.gz',parse_dates=['date']).set_index(['date','ticker'])
    bars,plans=storia.rientro.read_inputs()
    frame=bars.query('market==@market and bps==15').set_index('date')
    local=plans.query('market==@market and bps==15')
    reserve=storia.rientro.books_for(frame,local,{'U75':{}})['U75'][['known','target','target_benchmark']]
    power=365.2425/(old.index[-1]-old.index[0]).days
    base=(old.iloc[-1]/old.iloc[0])**power-1
    rows=[]
    for ev in events.itertuples():
        sig=scores.copy()
        sig.loc[sig.date.eq(ev.date),'high']=False
        rule=Veto(tape,q['tickers'],dates,cand,sig)
        book=core(study,ctx,market,rule,15,0)
        nav,_=apply_reserve(market,ctx,book,old.index,15,reserve)
        growth=(nav.iloc[-1]/nav.iloc[0])**power-1
        rows.append(dict(veto_disattivato=ev.date,proposta=ev.b,mantenuto_in_origine=ev.selected,
                         cagr=growth,delta_cagr=growth-base,maxdd=(nav/nav.cummax()-1).min(),
                         veti_residui=sum(r['status']=='veto' for r in rule.log)))
    pd.DataFrame(rows).to_csv(OUT/'INFLUENZA_USA.csv',index=False)
if __name__=='__main__':run(*(Path(p).resolve() for p in sys.argv[1:4]))
