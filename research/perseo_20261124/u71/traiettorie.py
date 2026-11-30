"""Episodi non sovrapposti scelti per percorso del mercato e leadership relativa."""
import numpy as np
from scipy.stats import rankdata


def path_features(close,k,reps):
    window=close[k-63:k+1,reps]
    daily=np.diff(np.log(window),axis=0).reshape(3,21,len(reps))
    count=np.isfinite(daily).sum(axis=1)
    ret=21*np.nansum(daily,axis=1)/np.maximum(1,count)
    ret[count<15]=np.nan
    paths=[]
    for r in ret:
        v=r[np.isfinite(r)]
        assert len(v)>=8
        lo,median,hi=np.quantile(v,[.25,.5,.75])
        paths.extend([median,(v>0).mean(),hi-lo])
    return np.asarray(paths)


def correlations(past,current):
    """Spearman on common families; neutral distance when coverage is insufficient."""
    valid=np.isfinite(past)&np.isfinite(current)
    if valid.sum()<20:
        return 0.
    a,b=rankdata(past[valid]),rankdata(current[valid])
    a-=a.mean();b-=b.mean()
    norms=np.linalg.norm(a)*np.linalg.norm(b)
    return (a@b)/norms if norms else 0.


def forecast(paths,now,hist,local,labels,ids,begins,ends,groups):
    from panieri import group_peers,ranks
    scale=np.maximum(.01,paths.std(axis=0))
    distance_path=np.minimum(3,np.abs((paths-now)/scale).mean(axis=1))
    leadership=np.empty(len(paths))
    for j in range(len(paths)):
        old=hist[j,ids,:2]
        leadership[j]=1.-.5*(correlations(old[:,0],local[:,0])+correlations(old[:,1],local[:,1]))
    distance=.5*(distance_path+leadership)
    selected=[]
    for j in np.argsort(distance,kind='stable'):
        if all(ends[j]<=begins[p] or ends[p]<=begins[j] for p in selected):
            selected.append(j)
        if len(selected)==12:
            break
    weights=1/(1+distance[selected]);weights/=weights.mean()
    return score_episodes(labels,ids,groups,selected,weights),np.asarray(selected),distance[selected]


def score_episodes(labels,ids,groups,selected,weights):
    from panieri import group_peers,ranks
    ys=labels[selected][:,ids]
    mass=np.sum(np.isfinite(ys)*weights[:,None],axis=0)
    scores=[]
    for values,mean in [(np.nan_to_num(ys),.5),(ys>=.75,.25)]:
        sums=weights@values
        prior=group_peers((sums+8*mean)/(mass+8),groups)
        scores.append((sums+8*prior)/(mass+8))
    return .5*(ranks(scores[0])+ranks(scores[1]))
