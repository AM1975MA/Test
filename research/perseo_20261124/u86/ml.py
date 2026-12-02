"""Walk-forward exit/re-entry models. Input and output periods are local trading sessions."""
import argparse
import importlib.util
import sys
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.ensemble import ExtraTreesRegressor

HERE=Path(__file__).resolve().parent
OUT=HERE/"results"
sys.path.insert(0,str(HERE.parent/"u84"))
import studio as u84
from prepara import MARKETS
from studio import performance
spec=importlib.util.spec_from_file_location("u74_portfolio",HERE.parent/"u74/studio.py")
u74=importlib.util.module_from_spec(spec)
sys.modules[spec.name]=u74
spec.loader.exec_module(u74)

FEATURES=["core3","core10","core21","core_dd","risk_ratio","market5","market21","market_dd","corr"]
LABELS=["exit10","enter3"]
REGION={"USA":"US","EU":"Europe","TR":"Europe"}
START=pd.Timestamp("2022-01-01")
COMPRESS={"method":"gzip","mtime":0}


def panel_for(nav,market,cache):
    idx=nav.index
    close=pd.read_pickle(cache/f"{market}_C.pkl")[MARKETS[market]].loc[:idx[-1]]
    op=pd.read_pickle(cache/f"{market}_O.pkl")[MARKETS[market]].loc[:idx[-1]]
    core=np.log(nav)
    bm=np.log(close.where(close>0))
    vol=core.diff().rolling(20,min_periods=15).std().replace(0,np.nan)
    vol_b=bm.diff().rolling(20,min_periods=15).std().replace(0,np.nan)
    frame=pd.DataFrame(index=idx)
    for lag in (3,10,21):
        frame[f"core{lag}"]=(core.diff(lag)/(vol*np.sqrt(lag))).shift()
    frame["core_dd"]=(core-core.rolling(63,min_periods=50).max()).shift()
    frame["risk_ratio"]=(core.diff().rolling(10).std()/core.diff().rolling(63,min_periods=50).std().replace(0,np.nan)).shift()
    # Features for an opening may use only prints dated before that local session.
    # Join to the immediately preceding benchmark date. Keep missing source prints missing.
    def prior(series):
        j=series.index.searchsorted(idx,side="left")-1
        values=series.to_numpy()[np.maximum(j,0)].copy()
        stale=(idx-series.index[np.maximum(j,0)]).days>7
        values[(j<0)|stale]=np.nan
        return values
    for lag in (5,21):
        frame[f"market{lag}"]=prior(bm.diff(lag)/(vol_b*np.sqrt(lag)))
    frame["market_dd"]=prior(bm-bm.rolling(63,min_periods=50).max())
    open_log=np.log(op.reindex(idx))
    frame["corr"]=core.diff().rolling(63,min_periods=40).corr(open_log.diff()).shift()
    frame["date"]=idx
    frame["market"]=market
    frame["maturity"]=pd.Series(idx,index=idx).shift(-10)
    frame["exit10"]=np.log1p(-.0038)-(core.shift(-10)-core)
    frame["enter3"]=core.shift(-3)-core
    return frame.reset_index(drop=True).replace([np.inf,-np.inf],np.nan)


def predict(train,test,linear):
    x=train[FEATURES].to_numpy()
    y=train[LABELS].clip(-.25,.25).to_numpy()
    freq=train.market.value_counts()
    region_count=train.market.drop_duplicates().map(REGION).value_counts()
    w=(1/(train.market.map(freq)*train.market.map(REGION).map(region_count))).to_numpy()
    w=w/w.sum()
    query=test[FEATURES].to_numpy()
    if not linear:
        model=ExtraTreesRegressor(n_estimators=128,max_depth=4,min_samples_leaf=40,
                                  random_state=86,n_jobs=2,max_features=1.0)
        model.fit(x,y,sample_weight=w*len(w))
        return model.predict(query)
    center=w@x
    sd=np.sqrt(w@((x-center)**2))
    sd[sd<1e-10]=1.
    z=(x-center)/sd
    target=w@y
    coef=np.linalg.solve((z.T*w)@z+.25*np.eye(z.shape[1]),(z.T*w)@(y-target))
    return target+((query-center)/sd)@coef


def forecast(books,cache,end=None):
    panels=[]
    for (parent,market,bps),nav in books.items():
        if bps==15:
            n=nav.loc[:end] if end is not None else nav
            panels.append(panel_for(n,market,cache).assign(parent=parent))
    data=pd.concat(panels,ignore_index=True)
    valid=data[FEATURES].notna().all(axis=1)
    history=data.loc[valid&(data.parent=="U75")&data[LABELS].notna().all(axis=1)]
    eligible=data.loc[valid&(data.date>=START)]
    audit=[]
    for period,testing in eligible.groupby(eligible.date.dt.to_period("M")):
        cutoff=period.start_time
        past=history[history.maturity<cutoff]
        for mode in ["forest","ridge","foreign"]:
            groups=testing.groupby(testing.market.map(REGION)) if mode=="foreign" else [("all",testing)]
            for region,test in groups:
                train=past.loc[past.market.map(REGION)!=region] if mode=="foreign" else past
                assert len(train)>=100 and train.maturity.max()<test.date.min()
                audit.append((cutoff,mode,region,train.date.min(),train.maturity.max(),len(train),len(test)))
                data.loc[test.index,[mode+"_exit",mode+"_enter"]]=predict(train,test,mode=="ridge")
    return data,audit


def states(frame,policy):
    if policy=="base":
        return pd.Series(False,index=frame.index)
    mode="forest" if policy in ("timer","lag2") else policy
    e=frame[mode+"_exit"].to_numpy()
    r=frame[mode+"_enter"].to_numpy()
    out=np.zeros(len(frame),dtype=bool)
    is_out=False
    since=-1
    for i,(benefit,reentry) in enumerate(zip(e,r)):
        if is_out:
            if i-since>=10 or (policy!="timer" and reentry>0):
                is_out=False
        elif benefit>0 and reentry<=0:
            is_out=True
            since=i
        out[i]=is_out
    result=pd.Series(out,index=frame.index)
    return result.shift(1,fill_value=False) if policy=="lag2" else result


def aggregate(nav,flag,bps):
    use=flag.ne(flag.shift(fill_value=False))
    use.iloc[-1]=False
    dates=nav.index
    rules={dates[i]:(.5 if flag.iat[i] else 1.,dates[i-1],0.,0.) for i in np.flatnonzero(use)}
    case=u74.Case("timing",bps=bps,tickets=2*bps/15)
    account=u74.account(nav,rules,case)
    # Independent daily budget from previous holdings and cash.
    expected=account.cash.shift()+account.units.shift()*nav
    np.testing.assert_allclose(account.pre.iloc[1:],expected.iloc[1:],rtol=1e-11)
    ledger=account.loc[account.fee.gt(0),["trade","fee"]].rename(columns={"trade":"notional","fee":"cost"})
    ledger=ledger.assign(ticker="portafoglio",kind="overlay",price=nav.loc[ledger.index]).reset_index()
    return account.pre,ledger


def native(src,flag,bps):
    matrix=np.broadcast_to(flag.to_numpy()[:,None],src.prices.shape)
    nav,_,trades,_=u84.simulate(src,matrix,.5,bps)
    ledger=pd.DataFrame(trades,columns=["date","ticker","kind","notional","price","cost"])
    return nav,ledger


def episode_rows(nav,flag):
    idx=np.flatnonzero(flag & ~flag.shift(fill_value=False))
    rows=[]
    for i in idx:
        if i==len(nav)-1:
            continue
        j=i+1
        while j<len(nav) and flag.iat[j]:
            j+=1
        stop=i+10
        complete=j<len(nav)
        after=j if complete else len(nav)-1
        rows.append((nav.index[i],nav.index[after],after-i,complete,
                     np.log(nav.iat[after]/nav.iat[i]),
                     np.log(nav.iat[stop]/nav.iat[after]) if complete and stop<len(nav) else np.nan))
    return rows


def run(cache):
    u84.CACHE=cache
    b=pd.read_csv(OUT/"BASE_U75.csv.gz",parse_dates=["date"])
    books={("U75",m,int(c)):g.set_index("date").nav for (m,c),g in b.groupby(["market","bps"])}
    src,src_prefix={},{}
    for market in MARKETS:
        for bps in (15,30):
            s=u84.source(market,bps)
            src[market,bps]=s
            src_prefix[market,bps]=u84.source(market,bps,"prefix")
            books["U83",market,bps]=pd.Series(s.nav,index=s.dates,name="nav").rename_axis("date")
    p,audit=forecast(books,cache)
    cutoff=min(s.dates[-1] for s in src_prefix.values())
    prefix,_=forecast(books,cache,end=cutoff)
    keys=["parent","market","date"]
    cols=[m+"_"+a for m in ("forest","ridge","foreign") for a in ("exit","enter")]
    np.testing.assert_allclose(p.set_index(keys).loc[prefix.set_index(keys).index,cols],
                               prefix.set_index(keys)[cols],equal_nan=True,rtol=0,atol=1e-13)
    summary=[];curves=[];orders=[];episodes=[];checks=[]
    for (parent,market,bps),base in books.items():
        book=p[(p.parent==parent)&(p.market==market)].set_index("date").reindex(base.index)
        partial=prefix[(prefix.parent==parent)&(prefix.market==market)].set_index("date")
        for policy in ("base","forest","ridge","timer","lag2","foreign"):
            flag=states(book,policy)
            shortflag=states(partial,policy)
            assert np.array_equal(flag.loc[shortflag.index],shortflag)
            if parent=="U75":
                n,ledger=aggregate(base,flag,bps)
                nshort,lshort=aggregate(base.reindex(shortflag.index),shortflag,bps)
            else:
                n,ledger=native(src[market,bps],flag,bps)
                ref=src_prefix[market,bps]
                nshort,lshort=native(ref,flag.reindex(ref.dates),bps)
            err=(n.loc[nshort.index]-nshort).abs().max()
            a=ledger[ledger.date<nshort.index[-1]].reset_index(drop=True)
            a2=lshort[lshort.date<nshort.index[-1]].reset_index(drop=True)
            pd.testing.assert_frame_equal(a,a2,check_dtype=False,rtol=1e-10,atol=1e-8)
            assert err<.001
            if policy=="base":
                np.testing.assert_allclose(n,base*10000/base.iloc[0],rtol=2e-9)
            tags=dict(parent=parent,market=market,bps=bps,policy=policy)
            checks.append(dict(**tags,prefix_nav_error=err,orders_prefix=len(a),orders_full=len(ledger)))
            curves.append(n.rename("nav").rename_axis("date").to_frame().assign(defensive=flag,**tags).reset_index())
            orders.append(ledger.assign(**tags))
            for x in episode_rows(base,flag):
                episodes.append(dict(**tags,**dict(zip(["exit","entry_or_end","sessions","closed","parent_log_return",
                                                        "early_vs_day10_log_return"],x))))
            for window,start in [("intero","2020"),("attivo","2022"),("2024+","2024"),("lug26+","2026-07-01")]:
                ss=n.loc[start:]
                summary.append(dict(**tags,window=window,**performance(ss),
                                    protective_sessions=int(flag.loc[ss.index].iloc[:-1].sum())))
    def save(frame,name):
        frame.to_csv(OUT/name,index=False,float_format="%.12g",
                     compression=COMPRESS if name.endswith(".gz") else None)
    save(p,"PREVISIONI.csv.gz")
    save(pd.DataFrame(audit,columns=["refit","model","region","first_obs","latest_maturity","n_train","n_predictions"]),"FIT.csv")
    save(pd.DataFrame(summary),"SINTESI.csv");save(pd.DataFrame(checks),"AUDIT.csv")
    save(pd.DataFrame(episodes),"EPISODI.csv");save(pd.concat(curves),"NAV.csv.gz")
    save(pd.concat(orders),"ORDINI.csv.gz")


if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("--cache",type=Path,default=Path("work84"))
    run(ap.parse_args().cache)
