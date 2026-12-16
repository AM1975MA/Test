"""Post-hoc sensitivity ET83B. No price filling. The horizon refers to observations."""
from decision import *
from copy import copy
def forecast():
    db,_=c.panel();a=c.unpack('actions');records=[];detail=[]
    f=read('forecast').set_index(D)
    for m in M:
        raw=c.carica(m);days=pd.DatetimeIndex(raw['dates']);names=pd.Index(raw['names'])
        work=[db[k] for k in sorted(db) if k[0]==m]
        for j,t in enumerate(work):
            if t.dt<'2022':continue
            u=copy(t);k=days.get_loc(t.dt)
            assert k>=80 and days[k-1]<pd.Timestamp(t.dt)
            cols=names.get_indexer(t.ix);assert min(cols)>=0
            x=raw['close'][k-80:k,cols]
            valid=np.isfinite(x)&(x>0)
            last=valid[-5:].any(0);count=valid.sum(0)
            sel=(valid&(valid[::-1].cumsum(0)[::-1]<=64))
            u.h=np.full(t.h.shape,np.nan)
            ok=last&(count>=64)
            u.h[:,ok]=x.T[sel.T&ok[:,None]].reshape(-1,64).T
            hist=work[j-3:j];b=a[(a.market==m)&(a.date==t.dt)].sort_values('action')
            z=decide(u,hist,b);old=f.loc[(m,t.dt)]
            assert old.action==z['action']
            if old.complete:assert old.votes==z['votes']
            if old.pair_votes>=0:assert old.pair_votes==z['pair_votes']
            records.append(z)
            for i in np.union1d(np.arange(10),t.ii[t.ii>=0]):
                v=np.flatnonzero(valid[:,i])
                detail.append(dict(market=m,date=t.dt,ticker=t.ix[i],positive64=valid[-64:,i].sum(),positive80=count[i],
                       freshness=80-v[-1] if len(v) else np.nan,span=80-v[-64] if ok[i] else np.nan))
    keep=D+['votes','gate','complete','pair_votes','pair_G','pair_C','pair_P','G','C','P']
    save(pd.DataFrame(records)[keep],'observed_forecast')
    zipped(pd.DataFrame(detail),'windows')
def measure():
    e=read('events').merge(read('observed_forecast'),on=D,suffixes=('','_b'),validate='1:1')
    assert len(e)==174 and (e.gate<=e.gate_b).all()
    scores=[];rank=[]
    for m in M:
        d=e[e.market==m]
        u=d[d.net.notna()];chg=u[u.gate!=u.gate_b]
        scores.append(dict(market=m,n=len(u),old=u.complete.sum(),new=u.complete_b.sum(),changes=len(chg),wins=(chg.net>0).sum(),
                    old_gain_pp=u.vs_keep.mean()*100,new_gain_pp=(u.gate_b*u.net).mean()*100,extra_pp=chg.net.sum()*100))
        p=d[d.pair.notna()&(d.pair_votes_b>=0)]
        for view,t in [('all',p),('recovered',p[p.pair_votes<0]),('since24',p[p.month>='2024'])]:
            for side,q in [('yes',t[t.pair_votes_b>=2]),('no',t[t.pair_votes_b<2]),('total',t)]:
                rank.append(dict(market=m,view=view,confirm=side,n=len(q),wins=(q.pair>0).sum(),rate=(q.pair>0).mean(),
                  gap_pp=q.pair.mean()*100,median_pp=q.pair.median()*100,minus_three_pp=q.pair.sort_values().iloc[:-3].mean()*100))
    save(scores,'observed_swap');save(rank,'observed_pairs')
    print(pd.DataFrame(scores).round(3).to_string(index=False))
    print(pd.DataFrame(rank).round(3).to_string(index=False))
if __name__=='__main__':
    if sys.argv[1]=='forecast':forecast()
    elif sys.argv[1]=='measure':measure()
    else:raise ValueError('forecast or measure')
