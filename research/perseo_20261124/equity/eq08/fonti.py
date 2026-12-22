"""Archivi storici ET201. Riduce gli input alla sola parte necessaria alla replica."""
from regole import *
def build(area):
    q=np.load(f'tmp/prices_{area}.npz')
    dd=pd.DatetimeIndex(q['dates'])
    names=pd.Index(q['tickers'][:-2]);n=len(names)
    bm=names.get_loc(q['bm'].item())
    fam=pd.read_csv(f'tmp/families_{area}.csv')
    np.testing.assert_array_equal(names,fam.ticker)
    ids=np.r_[0,71:101,171:201,271:301]
    masks=np.vstack((np.ones(n,bool),np.load(f'tmp/mask_{area}.npy')))[ids]
    a=np.load(f'tmp201/coppie_{area}_0.npz')
    ix=a['ix']
    base=np.load(f'tmp/plans_{area}_D.npz')
    np.testing.assert_array_equal(a['D'][:91],base['plan'][np.r_[ids[1:],0]])
    p=pd.read_csv('et12/dati/piani.csv').query("market==@area").reset_index(drop=True)
    np.testing.assert_array_equal(dd[ix].strftime('%Y-%m-%d'),p.date.iloc[:len(ix)])
    M=1+np.flatnonzero(~dd.to_period('M').duplicated())
    M=M[(M>=dd.searchsorted('2023-12'))&(M<len(dd))]
    t=ix.searchsorted(M-1)
    plans=np.maximum(M,ix[t])
    assert len(plans)==35 and (dd[plans].to_period('M')==dd[M].to_period('M')).all()
    pairs=a['D'][np.r_[90,0:90]][:,t[1:],:2].astype(int)
    rank=pd.concat([pd.read_csv(x) for x in sorted(Path('inputs/Perseo_F29/frozen/project/u76/results',area).glob('CANDIDATI_*.csv.gz'))],ignore_index=True)
    rank['last']=rank[['known','score_date']].max(axis=1)
    if area=='EU':
        local=pd.read_csv('inputs/Perseo_F29/results/calendar_eu.csv.gz')
        local['last']=local.last_local_session
        rank=pd.concat([local,rank[~rank.date.isin(local.date)]],ignore_index=True)
    orders=[];log=[]
    for i,k in zip(t[1:],plans[1:]):
        d=dd[k].strftime('%Y-%m-%d')
        f=rank[rank.date.str.startswith(d[:7])&rank.eligible&rank['rank'].notna()&rank.ticker.isin(names)]
        assert len(f)>0 and f.date.nunique()==1 and f['last'].notna().all()
        assert f.date.max()<=d and f['last'].max()<d and p.known[i]<p.date[i]<=d
        order=names.get_indexer(f.sort_values(['rank','ticker']).ticker)
        assert len(set(order))==len(order) and (order>=0).all()
        orders.append(np.pad(order,(0,n-len(order)),constant_values=-1))
        log.append([p.date[i],p.known[i],f.date.max(),f['last'].max()])
    print(area,n,names[bm],len(plans)-1,'piani',np.sum(plans[1:]>M[1:]),'rinvii calendario',flush=True)
    index=pd.DatetimeIndex(q['calendar']).get_indexer(dd)
    assert (index>=0).all()
    raw=q['close'][index]
    cl=pd.DataFrame(raw).ffill().to_numpy()
    np.savez_compressed(tmp/(area+'_input.npz'),dates=dd.to_numpy(),names=names.to_numpy(dtype='U'),bm=bm,
      fam=pd.factorize(fam.family)[0],masks=masks,plans=plans,pairs=pairs,orders=orders,log=np.asarray(log,dtype='U'),
      O=q['O'][:,:n],C=cl,closed=np.isfinite(raw),observed=q['observed'][:,:n])
if __name__=='__main__':
    for a in ['TR','EU','USA']:build(a)
