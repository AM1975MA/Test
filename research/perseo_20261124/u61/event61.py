"""Separate response around FOMC statements from tradable returns after the next opening."""
import argparse
from hashlib import file_digest
from pathlib import Path

import numpy as np
import pandas as pd

from run61 import CUTOFF, ordered, pair_value, prices, scores

SOURCE_SHA="2b91297c42cf692dd74f65eabf7ee97f81d452676e23fa02edb222bfa60f0d0a"


def events(xlsx):
    with xlsx.open("rb") as f:
        if file_digest(f,"sha256").hexdigest()!=SOURCE_SHA:
            raise ValueError("A later workbook is a separate vintage. Use the archived derived events for replication.")
    source=pd.read_excel(xlsx,sheet_name="Statements")
    day=pd.to_datetime(source.Date)
    use=(day.ge("2019-02-01") & source.Unscheduled.eq(0) & (source.UST2Y*source.SP500<0))
    output=pd.DataFrame(dict(date=day[use],timestamp_et=pd.to_datetime(source.loc[use,"date_time"]),
                             shock_bp=100*source.loc[use,"UST2Y"],equity_sign=np.sign(source.loc[use,"SP500"]).astype(int)))
    assert output.date.is_unique and output.timestamp_et.dt.hour.ge(12).all()
    return output.sort_values("date")


def exposures(bank,n):
    if len(bank)<12:
        return np.full(n,np.nan), np.zeros(n,int)
    x=np.array([x for d,x,y in bank[-24:]])[:,None]
    y=np.stack([y for d,x,y in bank[-24:]])
    valid=np.isfinite(y)
    counts=valid.sum(axis=0)
    with np.errstate(invalid="ignore",divide="ignore"):
        x0=np.where(valid,x-(valid*x).sum(axis=0)/counts,0.)
        y0=np.where(valid,y-np.nansum(y,axis=0)/counts,0.)
        slope=(x0*y0).sum(axis=0)/(x0*x0).sum(axis=0)
    return np.where(counts>=12,slope,np.nan),counts


def evaluate(market,ev,inputs,tr_cache):
    d,names,op,_=prices(market,inputs,tr_cache)
    names=np.array(names,dtype=str)
    groups={t:g for t,g in scores(market,inputs).groupby("signal_date")}
    dates=pd.DatetimeIndex(sorted(groups))
    bank,rows,picks=[],[],[]
    for e in ev.itertuples(index=False):
        k=d.searchsorted(e.date,side="right")
        if k<6 or k+6>=len(d) or (d[k]-d[k-1]).days>4:
            continue
        assert d[k-1]<=e.date<d[k]
        if bank:
            assert bank[-1][0]<d[k-1] and bank[-1][0]<e.date
        betas,counts=exposures(bank,len(names))
        j=dates.searchsorted(e.date)-1
        valid_score=j>=0 and (e.date-dates[j]).days<=45
        native=np.full(len(names),np.nan)
        stamp=pd.NaT
        if valid_score:
            stamp=dates[j]
            native=groups[stamp].set_index("ticker").score.reindex(names).to_numpy()
        top=ordered(native,names,10)
        mask=np.zeros(len(names),bool)
        mask[top]=True
        policy={"SHOCK":ordered(betas*e.shock_bp,names,2,mask),
                "NATIVO":top[:2],"NATIVO_COPERTO":ordered(native,names,2,mask & np.isfinite(betas))}
        usable=all(len(a)==2 for a in policy.values()) and len(top)==10
        meta=dict(market=market,date=e.date,period="STORIA" if e.date<CUTOFF else "ESTENSIONE",
                  timestamp_et=e.timestamp_et,shock_bp=e.shock_bp,known=stamp,entry=d[k],exit=d[k+5],
                  reaction_start=d[k-1],entry_lag=d[k+1],exit_lag=d[k+6],
                  history_events=min(len(bank),24),last_fit_end=bank[-1][0] if bank else pd.NaT,
                  top_eligible=int(np.sum(np.isfinite(betas[top]))),usable=usable)
        if usable:
            meta["identical"]=set(policy["SHOCK"])==set(policy["NATIVO"])
            for method,pair in policy.items():
                for role,idx in zip(("A","B"),pair,strict=True):
                    picks.append(dict(meta,method=method,role=role,ticker=names[idx],
                                      beta_per_bp=betas[idx],fit_observations=counts[idx]))
        # Record all policies before reading any current-event return.
        reaction=np.log(op[k]/op[k-1])
        if usable:
            for horizon,i,t in (("PRE",k-6,k-1),("REAZIONE",k-1,k),("POST5",k,k+5),("POST5_LAG",k+1,k+6)):
                outcome=np.log(op[t]/op[i])
                for method,pair in policy.items():
                    value=pair_value(pair,outcome)
                    meta.update({f"{horizon}_{method}_{role}":ret for role,ret in zip(("A","B","PAIR"),value,strict=True)})
        rows.append(meta)
        # The training label matures after this event's signal was constructed.
        bank.append((d[k],e.shock_bp,reaction-np.nanmedian(reaction)))
    return rows,picks


if __name__=="__main__":
    cli=argparse.ArgumentParser()
    source=cli.add_mutually_exclusive_group(required=True)
    source.add_argument("--workbook",type=Path)
    source.add_argument("--event-file",type=Path)
    cli.add_argument("--inputs",type=Path,required=True)
    cli.add_argument("--tr-cache",type=Path,default=Path("cache_tr"))
    cli.add_argument("--out",type=Path,required=True)
    opt=cli.parse_args();opt.out.mkdir(exist_ok=True,parents=True)
    if opt.workbook:
        ev=events(opt.workbook)
    else:
        ev=pd.read_csv(opt.event_file,parse_dates=["date","timestamp_et"],float_precision="round_trip")
    ev.to_csv(opt.out/"SHOCK_DERIVATI.csv",index=False)
    events_list,choices=[],[]
    for geo in ("USA","EU","TR"):
        r,p=evaluate(geo,ev,opt.inputs,opt.tr_cache)
        events_list.extend(r);choices.extend(p)
    pd.DataFrame(events_list).to_csv(opt.out/"EVENTI.csv",index=False)
    pd.DataFrame(choices).to_csv(opt.out/"SCELTE_EVENTI.csv",index=False)
