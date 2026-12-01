"""Breadth with an observable denominator and strictly prior US closes."""
import numpy as np
import pandas as pd

MACRO = ("COPERTURA", "OROLOGIO", "ENTRAMBE")
WEIGHTS = ("ADATTIVA", "INVERSA", "SEDUTA55", "SEDUTA60")


def ladder(close, us, market, observed, clock):
    def above(level,reference):
        good=level.notna() & reference.notna()
        numerator=level.gt(reference).sum(axis=1)
        if observed:
            return numerator.div(good.sum(axis=1).replace(0,np.nan)).shift().fillna(.5)
        return numerator.div(level.shape[1]).shift().fillna(.5)

    b21=above(close,close.shift(21))
    b63=above(close,close.shift(63))
    a63=above(close,close.rolling(63,min_periods=40).mean())
    a126=above(close,close.rolling(126,min_periods=80).mean())
    if market == "USA":
        source=close
    elif clock:
        source=us
    else:
        source=us.reindex(close.index, method=None)  # replaced with strict previous US row below
        ix=us.index.searchsorted(close.index,side="left")-1
        source=us[["SPY","HYG","IEF"]].iloc[np.maximum(ix,0)].set_axis(close.index).copy()
        source.loc[ix<0]=np.nan
    spy=source.SPY
    credit=source.HYG/source.IEF
    features=pd.DataFrame(dict(sv=spy/spy.rolling(200,min_periods=150).mean()-1,
                    credit=credit/credit.shift(21)-1,
                    vol=spy.pct_change(fill_method=None).rolling(20,min_periods=15).std()*np.sqrt(252)))
    if clock and market!="USA":
        ix=features.index.searchsorted(close.index,side="left")-1
        macro=features.iloc[np.maximum(ix,0)].set_axis(close.index).copy()
        macro.loc[ix<0]=np.nan
    else:
        macro=features.shift()
    macro=macro.fillna(dict(sv=0.,credit=0.,vol=.15))
    votes=sum(s.astype(int) for s in (macro.sv<-.025,b63<.40,a126<.40,macro.credit<0,macro.vol>.20))
    severe=(macro.sv<-.08)&(b21<.32)&(a63<.32)&(macro.vol>.24)
    return pd.Series(np.select([severe,votes>=4,votes>=3],[.25,.75,.95],default=1.),index=close.index)


def history_weight(mode, edge, history):
    n=len(history)
    if mode=="ADATTIVA":
        sample=np.array(history[-36:])
        if len(sample)<12:
            return .5,n,np.nan,np.nan
        mean=sample.mean()
        se=sample.std(ddof=1)/np.sqrt(len(sample))
        sign=np.sign(mean) if abs(mean)>se else 0.
        return .5+sign*np.sign(edge)/6,min(n,36),mean,se
    tilt={"SEDUTA55":.05,"SEDUTA60":.10,"INVERSA":-1/6}[mode]
    return .5+np.sign(edge)*tilt,n,np.nan,np.nan
