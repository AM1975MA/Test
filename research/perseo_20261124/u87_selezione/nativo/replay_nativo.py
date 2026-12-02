"""Confronto delle selezioni U87 con il motore nativo U44 e calendario U75."""
import argparse
from pathlib import Path
import sys
import warnings
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent.parent
CASES_TO_RUN = {"BASE":"FISSO","FABER_FISSO":"FISSO","RIDGE_FISSO":"FISSO",
                "FABER_NATIVO":"NATIVO","RIDGE_NATIVO":"NATIVO"}


def write(frame, dest):
    compression = {"method":"gzip","mtime":0} if dest.suffix==".gz" else None
    frame.to_csv(dest,index=False,float_format="%.15g",compression=compression)


def run_core(output):
    sys.path.insert(0,str(Path("u47_robustezza").resolve()))
    from core47 import CASES, FrozenCore, Recorder, Study, reentry
    from filtro import ScelteMensili
    s = Study()
    audit, navs, orders, decisions = [], [], [], []
    for name in ("USA","EU","TR"):
        m, fit, activation, _ = s.market(name)
        rec = Recorder(m,fit,activation)
        ref,_,bank = s.run(m,CASES[0],rec,save=True)
        s.check(m,CASES[0],ref["ledger"][:,0],False)
        q,dates,signal,corr,benchmark = m.ctx
        choices = pd.read_csv(HERE.parent/"results"/f"SCELTE_{name}.csv.gz",parse_dates=["date","executed"])
        for method,mode in CASES_TO_RUN.items():
            source = method.split("_")[0]
            table = choices.query("bps==15 and lag==0 and method==@source")
            layer = ScelteMensili(rec.tape,dates,q["tickers"],table,mode,s.engine,bank)
            controller = reentry.Controller("SHOCK_DEPTH",reentry.Inputs(q,benchmark),0)

            def execute(state,events,**kwargs):
                return s.engine(dict(state,_decision_observer=layer,_u47_overlay=None),events,**kwargs)

            _,book,_,stops,trades = s.replay.simulate(s.previous,execute,q,signal,corr,name,CASES[0],controller)
            check = s.replay.check_orders(q,book,trades,stops)
            vals = book["ledger"][:,0]
            if method == "BASE":
                s.check(m,CASES[0],vals,False)
            for trade in trades:
                orders.append(dict(market=name,method=method,date=dates[trade["index"]],**trade))
            audit.append(dict(market=name,method=method,opening_rows=len(vals),orders=len(trades),stops=len(stops),
                              fees=sum(t["cost_eur"] for t in trades),unit_error=check[0],cash_error=check[1],
                              max_abs_u44=np.max(abs(vals-ref["ledger"][:,0])) if method=="BASE" else np.nan))
            navs.append(pd.DataFrame(dict(market=name,method=method,date=dates,nav=vals)))
            decisions.extend(dict(market=name,method=method,**r) for r in layer.log)
            print(name,method,len(stops),len(trades),flush=True)
    write(pd.concat(navs),output/"CORE_NAV.csv.gz")
    write(pd.DataFrame(orders),output/"CORE_ORDINI.csv.gz")
    write(pd.DataFrame(audit),output/"AUDIT.csv")
    write(pd.DataFrame(decisions),output/"GATE.csv.gz")


def overlay(output):
    sys.path.insert(0,str(PROJECT/"u75"))
    from conti import CASES, planned, simulate
    sigs = pd.read_csv(PROJECT/"u75/SEGNALI.csv",parse_dates=["date","known"]).query("bps==15")
    quotes = pd.read_csv(PROJECT/"u75/BENCHMARK.csv.gz",parse_dates=["date"])
    official = pd.read_csv(PROJECT/"u86/results/BASE_U75.csv.gz",parse_dates=["date"]).query("bps==15")
    core = pd.read_csv(output/"CORE_NAV.csv.gz",parse_dates=["date"],float_precision="round_trip")
    navs, stats, months, parity = [],[],[],[]
    for name,group in core.groupby("market"):
        sig = sigs.query("market==@name")
        for method,g in group.groupby("method"):
            base = g.set_index("date").nav
            bmark = quotes.query("market==@name").set_index("date").open.reindex(base.index)
            s = sig[sig.date<=base.index[-1]]
            plan = planned(s,base.index,"CONFERMA",0)
            b = simulate(base,bmark,plan,CASES[0])
            if method=="BASE":
                known = official.query("market==@name").set_index("date").nav.reindex(b.index)
                np.testing.assert_allclose(b.nav,known,rtol=3e-12,atol=1e-8)
                parity.append(dict(market=name,openings=len(b),max_abs=(b.nav-known).abs().max()))
            nav = b.loc["2022-01-01":].nav
            annualized = (nav.iloc[-1]/nav.iloc[0])**(365.2425/(nav.index[-1]-nav.index[0]).days)-1
            stats.append(dict(market=name,method=method,cagr=annualized,maxdd=(nav/nav.cummax()-1).min()))
            rr = nav.reindex(s.loc[s.date>=nav.index[0],"date"]).pct_change().dropna()
            months.extend(dict(market=name,method=method,end=d,net=v) for d,v in rr.items())
            navs.append(b[["nav","post","fee","turn_u44","turn_benchmark"]].assign(market=name,method=method).reset_index())
    result = []
    monthly=pd.DataFrame(months)
    for name,g in monthly.groupby("market"):
        wide = g.pivot(index="end",columns="method",values="net")
        n=len(wide)
        assert n==54 and wide.notna().all().all()
        rng = np.random.default_rng(8701)
        draws = ((rng.integers(0,n,(5000,(n+5)//6))[:,:,None]+np.arange(6))%n).reshape(5000,-1)[:,:n]
        for method in wide.columns:
            delta = wide[method] - wide["BASE"]
            low,high = np.quantile(delta.to_numpy()[draws].mean(1),[.025,.975])
            result.append(dict(market=name,method=method,n=n,mean_excess=delta.mean(),lo=low,hi=high))
    write(pd.DataFrame(result).merge(pd.DataFrame(stats),on=["market","method"]),output/"SINTESI.csv")
    write(pd.DataFrame(parity),output/"PARITA_U75.csv")
    write(monthly,output/"MESI.csv.gz")
    write(pd.concat(navs),output/"NAV_U75.csv.gz")


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("step",choices=["core","overlay"])
    parser.add_argument("--out",type=Path,default=HERE/"results")
    args=parser.parse_args()
    args.out.mkdir(exist_ok=True,parents=True)
    warnings.filterwarnings("ignore",category=RuntimeWarning)
    (run_core if args.step=="core" else overlay)(args.out)
