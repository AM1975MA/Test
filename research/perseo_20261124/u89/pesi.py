"""Diagnosi economica a calendario U75 fissato, dopo l'analisi della coppia."""
import sys
from unittest.mock import patch
import numpy as np
import pandas as pd
from archivi_u89 import OUT,PROJECT,MARKETS,BEGIN,u75,metrics,save

def main():
    sys.path.insert(0,str(PROJECT/'u87_esecuzione'))
    import storia
    flows=pd.read_csv(OUT/'PREVISIONI.csv.gz',parse_dates=['date']).set_index(['market','date','ticker'])
    plans=pd.read_csv(PROJECT/'u75/SEGNALI.csv',parse_dates=['date']).query('bps==15')
    prices,reserves=storia.rientro.read_inputs()
    details=[];orders=[];paths=[];summary=[]
    for market in MARKETS:
        tape=storia.instrument_tape(market)
        days,names,mark,obs,weights,stops,native=tape
        frame=prices.query('market==@market and bps==15').set_index('date')
        res=reserves.query('market==@market and bps==15')
        reserve=storia.rientro.books_for(frame,res,{'U75':{}})['U75'][['known','target','target_benchmark']]
        local=plans[plans.market.eq(market)].set_index('date')
        modes={'U75':weights,'META':weights.copy(),'MODELLATO':weights.copy(),'INVERSO':weights.copy()}
        pair=None
        for k,day in enumerate(days.index):
            if day in local.index:
                pair=None
                p=local.loc[day]
                ka,kb=(market,day,p.a),(market,day,p.b)
                if ka in flows.index and kb in flows.index and p.a in names and p.b in names:
                    score_a=flows.at[ka,'forecast'];score_b=flows.at[kb,'forecast']
                    if score_a!=score_b:
                        pair=names.get_loc(p.a),names.get_loc(p.b),score_a>score_b
                        details.append(dict(market=market,date=day,a=p.a,b=p.b,score_a=score_a,score_b=score_b))
            if pair is None:continue
            ia,ib,first=pair;wa,wb=weights[k,[ia,ib]]; total=wa+wb
            if min(wa,wb)<=1.e-10:continue
            for key,share in [('META',.5),('MODELLATO',2/3 if first else 1/3),('INVERSO',1/3 if first else 2/3)]:
                modes[key][k,ia]=total*share; modes[key][k,ib]=total*(1-share)
        for bps in [15,30]:
            for method,mat in modes.items():
                with patch.object(storia,'FEE',bps/1.e4):
                    nav,o=storia.simulate(market,(days,names,mark,obs,mat,stops,native),reserve)
                if bps==15 and method=='U75':
                    np.testing.assert_allclose(nav.nav,u75(market),rtol=0.,atol=.000002)
                cg,dd=metrics(nav.nav.loc[BEGIN:])
                summary.append(dict(market=market,method=method,bps=bps,cagr=cg,maxdd=dd,orders_since_2022=(o.date>=BEGIN).sum()))
                paths.append(nav[['nav']].reset_index().assign(market=market,method=method,bps=bps))
                orders.append(o.assign(market=market,method=method,bps=bps))
    save(pd.DataFrame(details),'COPPIE_COPERTE.csv');save(pd.DataFrame(summary),'PESI_ESEGUITI.csv')
    save(pd.concat(paths),'NAV_PESI.csv.gz');save(pd.concat(orders),'ORDINI_PESI.csv.gz')

if __name__=='__main__':main()
