"""One row per origin with at least one inactive tag. See README for the bit layout."""
from learn import *
def export(m):
    d=inputs(m);day=d['day'];T=len(day)
    i,j=np.nonzero(d['risk'])
    b=dict(day_index=i.astype(np.uint16),ticker_index=j.astype(np.uint16),risk=d['risk'][i,j])
    for h in H:
        end,y,ok=target(d,h)
        # 32768 insufficient follow-up, 16384 observation gap
        b['y'+str(h)]=np.where(i+end>=T,32768,np.where(ok[i,j],y[i,j]&b['risk'],16384)).astype(np.uint16)
        assert not ((b['y'+str(h)]&8191)&~b['risk']).any()
    np.savez_compressed(O/(m+'_ledger.npz'),**b)
if __name__=='__main__':
    for m in markets:export(m)
