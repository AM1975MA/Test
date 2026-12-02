"""Finite holding periods for selling a rebound or a short overextension."""
import numpy as np
import pandas as pd

FAMILIES = ("rimbalzo", "rimbalzo_mercato", "debole_anticipata", "rialzo_rapido")

def signals(close, benchmark, family, recovery, lag=1):
    average = close.rolling(63, min_periods=50).mean()
    ema = close.ewm(span=5, adjust=False).mean()
    weak = close.lt(average) & close.le(.92*close.rolling(63,min_periods=50).max())
    cross = close.gt(ema) & close.shift().le(ema.shift())
    if family == "rimbalzo":
        trigger = cross & weak
    elif family == "rimbalzo_mercato":
        trigger = (cross & weak).mul(close[benchmark].lt(average[benchmark]),axis=0)
    elif family == "debole_anticipata":
        trigger = weak & ~weak.shift(fill_value=False)
    elif family == "rialzo_rapido":
        ret = np.log(close).diff()
        vol = ret.rolling(20,min_periods=18).std().shift(3)
        stretched = close.gt(average) & np.log(close/close.shift(3)).gt(2*3**.5*vol)
        trigger = stretched & ~stretched.shift(fill_value=False)
    else:
        raise ValueError(family)
    recover = (close.lt(ema) | close.gt(close.shift().rolling(20,min_periods=18).max())).to_numpy()
    triggers = trigger.to_numpy()
    timeline = np.zeros_like(triggers)
    remaining = np.zeros(close.shape[1],dtype=int)
    for i, decision in enumerate(triggers):
        held = remaining>0
        remaining[held] -= 1
        if recovery == "prezzo":
            remaining[held & recover[i]] = 0
        remaining[~held & decision] = 5
        timeline[i] = remaining>0
    return pd.DataFrame(timeline,index=close.index,columns=close.columns).shift(lag,fill_value=False)
