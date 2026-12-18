"""Reconstruct probabilities on a given day, starting at latest earlier checkpoint."""
from learn import *
import sys
def query(m,date,h):
    d=inputs(m);day=d['day'];t=list(day).index(date)
    end,y,ok=target(d,h)
    old=np.flatnonzero(day<date[:4])
    if len(old):
        a=old[-1]
        state=np.load(O/(m+'_states.npz'))['h%d_%s'%(h,day[a][:4])].copy()
    else:a=-1;state=empty()
    for b in range(a+1,t+1):
        if b>end:update(state,d,y,ok,b-end-1)
    j=d['rows'][t];risk=(d['risk'][t,j,None]&bits)>0
    p=predict(state,d,t)[-1];flags=alert(p,risk)
    recorded=np.load(O/(m+'_alerts.npz'))[str(h)][t,j]
    assert np.array_equal(recorded,(flags*bits).sum(axis=1))
    i,k=np.nonzero(risk)
    return pd.DataFrame(dict(m=m,date=date,h=h,ticker=d['tick'][j[i]],tag=np.array(tags)[k],probability=p[i,k],alert=flags[i,k]))
if __name__=='__main__':
    print(query(sys.argv[1],sys.argv[2],int(sys.argv[3])).to_csv(index=False),end='')
