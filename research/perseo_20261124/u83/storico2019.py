"""Pre-2020 paired prediction check, without extending upstream model vintage claims."""
from pathlib import Path
import argparse
import numpy as np
import pandas as pd
from replay import session_stats
from selection import decide, scores

def load(m):
    with np.load(Path("work76")/f"{m}_quotes.npz") as z:
        dates=pd.DatetimeIndex(z["dates"]);ix=dates<"2020-01-01"
        return {k:pd.DataFrame(z[k][ix],index=dates[ix],columns=z["names"]) for k in ("O","C")}

def main(dest):
    usa=load("USA")["C"];us_scores=scores("USA").loc[:"2019-12-31"]; rows=[]
    for market in ("USA","EU","TR"):
        bars=load(market);close=bars["C"];local=scores(market).loc[:"2019-12-31"]
        days=close.index[~close.index.to_period("M").duplicated()]
        for day,end in zip(days,days[1:]):
            if day==days[0] or any(not ((score.index<day)&(score.index>=day-pd.Timedelta(days=7))).any()
                                  for score in (local,us_scores)):
                rows.append(dict(market=market,day=day,maturity=end,usable=False,reason="no_previous_bars_or_current_scores"))
                continue
            plan=decide(day,market,close,usa,local,us_scores,pd.Series(True,index=close.columns))
            a,b=plan["pair"]
            row=dict(market=market,day=day,maturity=end,a=a,b=b,reason_a=plan["reason"][0],reason_b=plan["reason"][1],usable=False)
            if a and b and a!=b:
                n,v=session_stats(a,b,day,bars)
                o=bars["O"].loc[[day,end],[a,b]]
                if n>=50 and v["TOTALE"] and (o>0).all().all():
                    g=np.log(o.iloc[-1]/o.iloc[0]);spread=g.iloc[0]-g.iloc[1]
                    sign=np.sign(v["TOTALE"])
                    row.update(usable=True,n=n,score=v["TOTALE"],correct=sign*spread>0,edge=sign*spread,slot1_correct=spread>0,
                               tilted_minus_equal=sign*(np.exp(g.iloc[0])-np.exp(g.iloc[1]))/6)
            rows.append(row)
    pd.DataFrame(rows).to_csv(dest,index=False)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("dest",type=Path);main(p.parse_args().dest)
