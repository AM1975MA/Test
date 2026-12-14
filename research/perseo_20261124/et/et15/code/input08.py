"""Frozen ET06 engine. Only distances, activation and the explicit depth diagnostic vary."""
from simula06 import *
import itertools,engine23
from types import SimpleNamespace
U,V,S='UNICA','Volatilita','Senza'
M='MarketOff'
WORKERS=int(os.environ.get('ET08_N','6'))
@lru_cache(maxsize=9)
def data(m,period='main'):
    z=context(m,period=='cut')
    n=len(z.days) if period!='early' else z.days.get_loc(BEGIN)+1
    q={key:(val[:,:n] if key in ['d1','d2','weights','alt'] else val if key=='tickers' else val[:n]) for key,val in z.q.items()}
    days=z.days[:n]
    with np.load(D/(m+'.npz'),allow_pickle=False) as src:
        cl=pd.DataFrame(src['close'],index=pd.DatetimeIndex(src['calendar']),columns=q['tickers'][:-2]).loc[:days[-1]]
    alert=((cl/cl.rolling(63,min_periods=50).max()<=.92)|(cl/cl.shift(5)<=.95)).shift(fill_value=False).loc[days]
    ma=alert[z.bm].to_numpy()[:,None];aa=np.column_stack((alert,np.zeros((n,2),bool)))
    sig=z.feat['sigma'][:n]
    start=0 if period=='early' else days.get_loc(BEGIN)
    return SimpleNamespace(days=days,start=start,q=q,bm=z.bm,tape=z.tape[:n],ma=ma,aa=aa,sig=sig,cl=cl.loc[days,z.bm].to_numpy(),m=m,period=period)
