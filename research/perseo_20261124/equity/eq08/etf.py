"""EQ08-ETF. Replica delle fasi EQ04 con sole informazioni <= chiusura."""
from regole import *
from scipy.cluster.hierarchy import linkage,cut_tree
def phase(r5,r21,r63,old5,old21):
    return levels[np.where(r21>=0,
        np.where(r5<0,4,np.where((old21<=0)|(r63<=0),1,np.where(r5>old5,2,3))),
        np.where(r5>0,0,np.where((old21>=0)|(r63>=0),5,np.where(r5<old5,6,7))))]
def snapshot(cl,obs,bm):
    assert len(cl)==len(obs)==127
    with np.errstate(divide='ignore',invalid='ignore'):
        rr=np.diff(np.log(cl),axis=0)
    count=(obs[1:]&obs[:-1]).sum(0)
    ids=np.flatnonzero((count>=100)&np.isfinite(rr).all(0)&(np.std(rr,axis=0)>1e-10))
    n=cl.shape[1];assert len(ids)>=40
    x=rr[:,ids];x-=x.mean(0);x/=np.linalg.norm(x,axis=0)
    code=cut_tree(linkage(x.T,method='ward'),n_clusters=40).ravel()
    cid=np.arange(n)+40;cid[ids]=code
    num=np.bincount(code)[code]-1
    ret=np.stack([cl[-1-lag]/cl[-1-lag-d]-1 for lag,d in [(0,5),(0,21),(0,63),(5,5),(5,21)]])
    assert np.isfinite(ret[:,bm]).all()
    z=ret[:,ids]
    others=np.array([np.divide(np.bincount(code,weights=v)[code]-v,num,out=np.zeros_like(v),where=num>0) for v in z])
    risk=np.full((n,3),.5)
    risk[:,2]=phase(*ret[:,bm]);risk[ids,0]=phase(*z);risk[ids,1]=phase(*others)
    ready=np.zeros(n,bool);ready[ids]=obs[-1,ids]
    return risk,cid,ready,n-len(ids),np.count_nonzero(num==0)
def records(data,dates):
    obs=data['observed'];bm=int(data['bm'])
    cl=pd.DataFrame(np.where(obs,data['C'],np.nan)).ffill().to_numpy()
    plans=data['plans'];ranks=data['orders'];log=data['log']
    for j,k in enumerate(plans[1:]):
        prev=plans[j]-1
        friday=pd.date_range(dates[prev]+pd.Timedelta(days=1),dates[k-1]-pd.Timedelta(days=1),freq='W-FRI')
        week=dates[:k].searchsorted(friday,side='right')-1
        stamps=np.r_[np.unique(week[(week>prev)&(week<k-1)]),k-1]
        tape=[];neutral=single=missing=0
        for d in stamps:
            risk,cid,ready,na,solo=snapshot(cl[d-126:d+1],obs[d-126:d+1],bm)
            tape.append(risk);neutral+=na;single+=solo
            missing+=(cid[data['pairs'][:,j]]>=40).sum()
        rank=ranks[j];rank=rank[rank>=0]
        origin,known,order,last=log[j].tolist()
        assert pd.Timestamp(known)<pd.Timestamp(origin)<=dates[k] and pd.Timestamp(last)<dates[k]
        yield k,stamps,np.stack(tape),cid,rank,ready,dict(origin=origin,pair_known=known,rank_date=order,last_rank=last,
               neutral=neutral,singletons=single,missing_in_pairs=missing,benchmark=data['names'][bm])
if __name__=='__main__':
    area=sys.argv[1]
    d=dict(np.load(tmp/(area+'_input.npz')))
    dates=pd.DatetimeIndex(d['dates'])
    process(area,dates,d['names'],d['masks'],d['fam'],d['pairs'],records(d,dates))
