"""Aggregate accounts, attribute daily P&L, and compare paired calendar months."""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd

HERE=Path(__file__).resolve().parent
SPECS=(("U76","USA"),("U76","EU"),("U76","TR"),("U78","TR"))
START=pd.Timestamp("2020-01-02")
END=pd.Timestamp("2026-11-13")
KEEP=("TOTALE","SEDUTA","CONSENSO","DISACCORDO","TOTALE_INV")
CUT=pd.Timestamp("2023-06-15")


def account(folder,fee):
    t=pd.read_csv(folder/"NAV.csv.gz",parse_dates=["date"])
    s=t[(t.bps==fee)&(t.method=="U76")].set_index("date").nav
    assert s.index.is_unique and s.index.is_monotonic_increasing
    return s


def monthly(s):
    heads=s.groupby(s.index.to_period("M")).head(1)
    boundaries=pd.concat([heads,s.tail(1)])
    return pd.Series(np.diff(np.log(boundaries)),index=heads.index)


def performance(s):
    years=(s.index[-1]-s.index[0]).days/365.25
    return (s.iloc[-1]/s.iloc[0])**(1/years)-1,(s/s.cummax()-1).min()


def difference(r,b,ix):
    return np.expm1(r[ix].mean(axis=1)*12)-np.expm1(b[ix].mean(axis=1)*12)


def periods(n):
    rng=np.random.default_rng(12831)
    start=rng.integers(0,n,size=(30000,(n+5)//6))
    return ((start[:,:,None]+np.arange(6))%n).reshape(len(start),-1)[:,:n]


def pnl(folder,bars,fee=15):
    nav=account(folder,fee)
    trades=pd.read_csv(folder/"ORDINI.csv.gz",parse_dates=["date"])
    trades=trades[(trades.method=="U76")&(trades.bps==fee)]
    cols=sorted(set(trades.ticker))
    prices=bars["O"][cols].fillna(bars["C"][cols].ffill().shift()).fillna(1.).loc[nav.index]
    def pivot(value):
        return trades.pivot_table(index="date",columns="ticker",values=value,aggfunc="sum").reindex(index=nav.index,columns=cols).fillna(0.)
    units=pivot("units")
    fees=pivot("cost")
    overnight=(units.cumsum().shift().fillna(0.)*(prices.shift(-1)-prices))
    fills=units*prices.shift(-1)-pivot("notional")
    gross=overnight+fills
    gross["[commissioni]"]=-fees.sum(axis=1)
    r=nav.shift(-1)/nav-1
    contrib=gross.div(nav,axis=0).iloc[:-1]
    err=(contrib.sum(axis=1)-r.iloc[:-1]).abs().max()
    assert err<1e-8,err
    mult=pd.Series(np.divide(np.log1p(r),r,out=np.ones(len(r)),where=r.ne(0)),index=r.index)
    linked=contrib.mul(mult,axis=0).iloc[:len(contrib)].sum()
    assert abs(linked.sum()-np.log(nav.iloc[-1]/nav.iloc[0]))<2e-7
    return linked


def analyze(work,raw,dest):
    dest.mkdir(exist_ok=True,parents=True)
    summary=[]; intervals=[]; bymonth=[]; annual=[]; legs=[]; regular=[]; audits=[]; widths=[]; noms=[]; swaps=[]
    for parent,market in SPECS:
        path=work/"full"/parent
        base=HERE.parent/"u76/results"/market if parent=="U76" else raw/"work78/accounts/COMPACT125"/market
        with np.load(raw/"work76"/f"{market}_quotes.npz") as z:
            bars={k:pd.DataFrame(z[k],index=pd.DatetimeIndex(z["dates"]),columns=z["names"]) for k in ("O","C")}
        bench_pnl=pnl(base,bars)
        for folder in [base,*sorted(path.glob("*/"+market))]:
            if folder!=base and not (folder/"CHECK.csv").exists():
                continue
            mode="GENITORE" if folder==base else folder.parent.name
            key=dict(parent=parent,market=market,mode=mode)
            for fee in (15,30):
                s=account(folder,fee);b=account(base,fee)
                assert s.index.equals(b.index) and s.index[0]==START and s.index[-1]==END
                c,dd=performance(s); cb,ddb=performance(b)
                for label,start,end in (("INTERO",START,END),("2020-23",START,"2024-01-01"),("2024+", "2024-01-01",END),
                                        ("ANTE_2026",START,"2026-01-01"),("RECENTE","2026-07-01",END)):
                    v=s.loc[start:end];w=b.loc[start:end]
                    ca,ma=performance(v)
                    summary.append(dict(**key,bps=fee,window=label,start=v.index[0],end=v.index[-1],cagr=ca,dd=ma,
                                    total=v.iloc[-1]/v.iloc[0]-1,cagr_pp=(ca-performance(w)[0])*100,
                                    final=v.iloc[-1]))
                r=monthly(s);ref=monthly(b);diff=r-ref
                assert len(diff)==83 and abs(r.sum()-np.log(s.iloc[-1]/s.iloc[0]))<1e-11
                if fee==15:
                    for date in diff.index:
                        bymonth.append(dict(**key,start=date,partial=date==diff.index[-1],net=np.expm1(r[date]),
                                            base=np.expm1(ref[date]),logdiff=diff[date]))
                    for year,h in r.groupby(r.index.year):
                        annual.append(dict(**key,year=year,net=np.expm1(h.sum()),base=np.expm1(ref.loc[h.index].sum())))
                r0=r.iloc[:-1].to_numpy();b0=ref.iloc[:-1].to_numpy()
                samples=difference(r0,b0,periods(len(r0)))
                y=(s.index[-1]-s.index[0]).days/365.25
                intervals.append(dict(**key,bps=fee,delta=c-cb,dd_gain=dd-ddb,
                            low=np.quantile(samples,.025),high=np.quantile(samples,.975),
                            low_four=np.quantile(samples,.025/4),high_four=np.quantile(samples,1-.025/4),
                            wins=(diff>1e-6).sum(),losses=(diff< -1e-6).sum(),
                            no_best_2=np.expm1((r.sum()-diff.nlargest(2).sum())/y)-cb,
                            negative_years=sum(diff.groupby(diff.index.year).sum()< -1e-8),best2="|".join(diff.nlargest(2).index.strftime("%Y-%m")),
                            min_omit_year=min(np.expm1(diff[diff.index.year!=yr].mean()*12) for yr in set(diff.index.year))))
            if folder==base:
                continue
            quality=pd.read_csv(folder/"CHECK.csv")
            for row in quality.to_dict("records"):
                audits.append(dict(**key,**row))
            cut=work/"prefix"/parent/mode/market
            if (cut/"CHECK.csv").exists():
                sysmod=__import__("sys")
                sysmod.path.insert(0,str(HERE.parent/"u76"))
                from verify76 import check_prefix
                nav_count,orders=check_prefix(folder,cut,str(CUT.date()))
                sig=pd.read_csv(folder/"SEGNALI.csv");c_sig=pd.read_csv(cut/"SEGNALI.csv")
                common=c_sig.columns.intersection(sig.columns)
                pd.testing.assert_frame_equal(sig.loc[sig.day<=str(CUT.date()),common].reset_index(drop=True),c_sig[common],rtol=1e-9,atol=1e-10)
                regular.append(dict(**key,cut=CUT,nav_rows=nav_count,order_rows=orders,signal_rows=len(c_sig)))
            if mode in KEEP:
                linked=pnl(folder,bars).subtract(bench_pnl,fill_value=0)
                for ticker,v in linked.items():
                    noms.append(dict(**key,ticker=ticker,log_contribution=v))
            if mode=="COPERTURA":
                risk=pd.read_csv(folder/"RISCHIO.csv",parse_dates=["day"]).set_index("day").loc[START:END]
                for year,g in risk.groupby(risk.index.year):
                    widths.append(dict(**key,year=year,days=len(g),mean_valid_63=g.available63.mean(),roster=int(g["columns"].iloc[0]),
                                change_days=(g.native!=g.applied).sum(),placebo_days=(g.native!=g.placebo).sum(),
                                mean_native=g.native.mean(),mean_applied=g.applied.mean()))
            if mode=="SCALA":
                c=pd.read_csv(folder/"TRASFERIMENTI.csv",parse_dates=["day"])
                rotations=pd.to_datetime(pd.read_csv(folder/"SEGNALI.csv").day)
                nextday=dict(zip(rotations,rotations.iloc[1:]))
                for row in c.itertuples():
                    end=nextday.get(row.day)
                    if end is None:continue
                    o=bars["O"].loc[[row.day,end],[row.chosen,row.parent]]
                    if (o>0).all().all():
                        lr=np.log(o.iloc[-1]/o.iloc[0]);swaps.append(dict(**key,day=row.day,slot=row.slot,chosen=row.chosen,
                            displaced=row.parent,us_rank=row.source_rank,log_advantage=lr.iloc[0]-lr.iloc[1]))
            if mode=="SEDUTA":
                sig=pd.read_csv(folder/"SEGNALI.csv",parse_dates=["day"])
                for i,row in enumerate(sig.iloc[:-1].itertuples()):
                    if row.n<50 or row.a==row.b or pd.isna(row.a) or pd.isna(row.b):continue
                    end=sig.iloc[i+1].day
                    o=bars["O"].loc[[row.day,end],[row.a,row.b]]
                    if not (o>0).all().all():continue
                    spread=np.log(o.iloc[-1]/o.iloc[0]);spread=spread.iloc[0]-spread.iloc[1]
                    for name in ("SEDUTA","NOTTE","TOTALE"):
                        sign=np.sign(getattr(row,name))
                        if sign:
                            legs.append(dict(parent=parent,market=market,mode=name,day=row.day,maturity=end,a=row.a,b=row.b,
                                  winner=row.a if sign>0 else row.b,correct=sign*spread>0,edge=sign*spread))
    for label,rows in [("CONTI",summary),("INTERVALLI",intervals),("MESI",bymonth),("ANNI",annual),
                       ("DIREZIONE",legs),("ATTRIBUZIONE_ETF",noms),("DENOMINATORI",widths),("REPLICHE",swaps),
                       ("AUDIT",audits),("PREFISSI",regular)]:
        pd.DataFrame(rows).to_csv(dest/(label+".csv"),index=False,float_format="%.12g")

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("work",type=Path);p.add_argument("raw",type=Path);p.add_argument("dest",type=Path)
    a=p.parse_args();analyze(a.work,a.raw,a.dest)
