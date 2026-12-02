"""Protect only the weaker, falling member of the pair selected by U83."""
import numpy as np
import pandas as pd
from prepara import CACHE

FAMILIES = ("coppia", "coppia_correlata")

def signals(close, market, family, recovery, lag=1, period="full"):
    plans=pd.read_csv(CACHE/period/market/"SEGNALI.csv",parse_dates=["day","known"])
    assert (plans.known<plans.day).all()
    # Each row of these aligned arrays is already available before that opening.
    ret={n:close.pct_change(n,fill_method=None).shift() for n in (5,21,63)}
    daily=close.pct_change(fill_method=None)
    state=pd.DataFrame(False,index=close.index,columns=close.columns)
    pairs={}
    for i,plan in plans.iterrows():
        a,b=plan.a,plan.b
        if pd.isna(a) or pd.isna(b) or a==b:continue
        dates=close.index[close.index>=plan.day]
        if i+1<len(plans):
            dates=dates[dates<plans.day.iloc[i+1]]
        if not len(dates):continue
        key=tuple(sorted((a,b)))
        if family=="coppia_correlata" and key not in pairs:
            pairs[key]=daily[a].rolling(63,min_periods=50).corr(daily[b]).shift()
        s={n:x.loc[dates,[a,b]].to_numpy() for n,x in ret.items()}
        valid=np.isfinite(s[63]).all(axis=1)&np.isfinite(s[21]).all(axis=1)
        if recovery=="rapido":
            valid &= np.isfinite(s[5]).all(axis=1)
        flag=np.ones(len(dates),dtype=bool)
        if family=="coppia_correlata":
            corr=pairs[key].loc[dates]
            valid &= corr.notna().to_numpy()
            flag=corr.ge(.80).to_numpy()
        for j,ticker in enumerate((a,b)):
            weak=(s[63][:,j]<s[63][:,1-j]) & (s[21][:,j]<0) & flag
            if recovery=="rapido":
                weak &= ~((s[5][:,j]>0) & (s[5][:,j]>s[5][:,1-j]))
            current=pd.Series(np.where(valid,weak.astype(float),np.nan),index=dates).ffill().fillna(0.)
            state.loc[dates,ticker]=current.to_numpy().astype(bool)
    return state.shift(lag-1,fill_value=False)
