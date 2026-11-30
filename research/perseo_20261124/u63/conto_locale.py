"""Confronto senza nomi importati, stessa realizzazione contabile U62 per ogni graduatoria."""
import argparse
import sys
from pathlib import Path
import numpy as np
import pandas as pd
from test_accelerazione import HERE, ROOT, MARKETS, prices
sys.path.insert(0,str(ROOT/"u62"))
from review62 import shadow, summarize_shadow, CUTOFF


def run(inputs,cache):
    ranks=pd.read_csv(HERE/"results/RANKING.csv",parse_dates=["date","end"])
    ref=pd.read_csv(ROOT/"u62/results/CONTI_OMBRA.csv")
    results=[]
    for m in MARKETS:
        d,n,o,_=prices(m,inputs,cache)
        local=ranks.query("market==@m and lag==0")
        for model in ("NATIVO","ACC","MOM"):
            kind=dict(NATIVO="native",ACC="acc",MOM="mom")[model]
            plans=[(r.date,r.end,r.native_names.split("|"),getattr(r,kind+"_names").split("|"))
                   for r in local.itertuples()]
            for lag in (0,1):
                for bps in (0,15,30):
                    ledger=shadow(m,d,n,o,plans,model,bps,lag)
                    metrics=summarize_shadow(ledger,d[d.get_loc(CUTOFF)+lag])
                    if model=="NATIVO":
                        for out in metrics:
                            old=ref[(ref.market==m)&(ref.lag==lag)&(ref.bps==bps)&(ref.policy==model)&(ref.period==out["period"])].iloc[0]
                            for key in ("ret","maxdd","cagr","orders","turnover"):
                                np.testing.assert_allclose(out[key],old[key],atol=1e-7,equal_nan=True)
                    results.extend(metrics)
    pd.DataFrame(results).to_csv(HERE/"results/CONTO_RANKING_LOCALE.csv",index=False,float_format="%.11g")


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--inputs",type=Path,required=True)
    p.add_argument("--cache",type=Path,default=Path("cache_tr"))
    args=p.parse_args()
    run(args.inputs,args.cache)
