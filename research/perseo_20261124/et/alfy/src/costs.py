import numpy as np
from .data import prev,C
from .features import roll

def costs(p):
    # Abdi-Ranaldo, aggregate 21 completed pairs, floor only after aggregation.
    mid=(np.log(p['high'])+np.log(p['low']))*.5
    c=np.log(p['close'])
    clean=(p['split']==1)&(p['div']==0)
    pair=np.where(clean,(prev(c)-prev(mid))*(prev(c)-mid),np.nan)
    s2=4*roll(pair,21)
    spread=np.sqrt(np.maximum(0,s2))*1e4
    return dict(spread_bps=spread,negative_estimate=s2<0,
                **{f'cost_{k}x_bps':k*(spread/2+C['commission_bps']) for k in C['stress']})
