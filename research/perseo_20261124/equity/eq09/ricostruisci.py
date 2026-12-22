"""EQ09. Ricalcola le fasi ETF su prefissi e verifica le coppie registrate."""
from pathlib import Path
import numpy as np,pandas as pd,sys
sys.path.insert(0,'eq08')
import etf
def run(a):
    src=dict(np.load('tmp08/'+a+'_input.npz'))
    old=dict(np.load('tmp08/'+a+'_piani.npz'))
    times=pd.read_csv('eq08/date_'+a+'.csv')
    dates=pd.DatetimeIndex(src['dates'])
    assert (times.pair_known<times.origin).all() and (times.origin<=times.plan).all()
    assert (times.last_rank<times.plan).all()
    np.testing.assert_array_equal(src['pairs'],old['picks'][0])
    offset=0;rows=[]
    for j,(k,stamps,tape,*_) in enumerate(etf.records(src,dates)):
        assert np.all(stamps<k) and k==old['plans'][j]
        assert list(dates[stamps].strftime('%Y-%m-%d'))==times.closes[j].split()
        np.testing.assert_array_equal(tape,old['tape'][offset:offset+len(tape)])
        offset+=len(tape)
        rows.append(dict(area=a,plan=dates[k],known=dates[k-1],weeks=len(stamps)-1,
                     rank_known=times.last_rank[j],pair_known=times.pair_known[j],match=True))
    assert offset==176 and len(rows)==34
    pd.DataFrame(rows).to_csv('eq09/letture_'+a+'.csv',index=False)
    print(a,offset,'letture identiche',flush=True)
if __name__=='__main__':
    for a in ('TR','EU','USA'):run(a)
