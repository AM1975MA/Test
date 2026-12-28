"""Collaudo interfaccia sequenziale su 3 cataloghi e 90 panieri."""
from risultati30 import *
from diretta import Diretta
import multiprocessing as mp,os
def test(g):
    count=0
    for m in areas:
        with np.load(q/f'seg_{g}_{m}.npz') as ar:z=dict(ar)
        with np.load(q/f'run_{g}_{m}.npz') as ar:
            atteso=np.c_[ar['wt'][15],ar['cap'][15],ar['mult'][15],ar['shift'][15]]
            flags=ar['flags']
        init,st,end=z['mo'][[27,48,-1]]
        keep=np.flatnonzero(z['keep']);days=pd.DatetimeIndex(z['dates'])
        l,cal=bank[m];o=cal.get_loc(days[0]);assert o>=22
        ids=z['BP_ids'];wt=z['BP_w'];cap=z['BP_cap']
        d=Diretta(dict(zip(ids[init-1],wt[init-1])))
        ans=[];sign=[]
        for i in range(init,end):
            table=dict(zip(keep,l[o+i-22:o+i,keep].T))
            y=d.passo(str(days[i].date()),ids[i],wt[i],cap[i],table)
            if i>=st:
                ans.append([*y['pesi'],y['tetto'],y['moltiplicatore_stop'],y['scarto_rientro']])
                sign.append(y['azioni'])
        np.testing.assert_allclose(ans,atteso,atol=1.e-12,rtol=0)
        np.testing.assert_array_equal(sign,flags[st:end])
        count+=len(ans)
    return count
if __name__=='__main__':
    bank={}
    for m in areas:
        with np.load(f'D2/inputs/Perseo_F29/frozen/corrette/{m}.npz') as raw:bank[m]=(np.log(raw['close']),pd.DatetimeIndex(raw['dates']))
    with mp.get_context('fork').Pool(int(os.getenv('JOBS',5))) as pool:count=sum(pool.map(test,groups))
    print('Obiettivi sequenziali replicati',count)
