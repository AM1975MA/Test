"""Esempi locali e stime degli esiti futuri del singolo ETF."""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent
sys.path.insert(0,str(PROJECT/'u69'))
from panieri import snapshot, input_window, ranks


def features(m, month, k):
    ids, state, old = snapshot(m,month,k)
    if state is None:
        return ids,None,None
    prices=input_window(m.close,k,month.reps[ids],m.label!='TR')
    returns=np.diff(np.log(prices[-64:]),axis=0)
    valid=np.isfinite(returns)
    values=np.where(valid,returns,0.)
    groups=month.groups[ids]
    group_ids=np.unique(groups[groups>=0])
    market_total=np.zeros(len(values));market_count=np.zeros(len(values),dtype=int)
    for group in group_ids:
        mask=groups==group
        count=valid[:,mask].sum(axis=1)
        market_total+=values[:,mask].sum(axis=1)/np.maximum(1,count)
        market_count+=count>0
    market=market_total/np.maximum(1,market_count)
    def beta(on):
        seen=valid & on[:,None] & (market_count[:,None]>0)
        n=seen.sum(axis=0)
        mx=(seen*market[:,None]).sum(axis=0)/np.maximum(n,1)
        my=(seen*values).sum(axis=0)/np.maximum(n,1)
        dx=market[:,None]-mx
        slope=np.sum(seen*dx*(values-my),axis=0)/np.maximum(1.e-12,np.sum(seen*dx**2,axis=0))
        return np.where(n>=6,slope,0.)
    up=beta(market>0)
    down=beta(market<0)
    all_beta=beta(np.ones(len(market),dtype=bool))
    residual=np.where(valid,values-all_beta*market[:,None],np.nan)
    std=np.nanstd(returns,axis=0)
    skew=np.nanmean((returns-np.nanmean(returns,axis=0))**3,axis=0)/np.maximum(std**3,1e-18)
    raw=np.column_stack([up,down,np.nansum(residual[-21:],axis=0),np.nansum(residual,axis=0),
                         np.nanstd(residual,axis=0),skew])
    design=np.column_stack([old[:,:5]+.5,*[ranks(z) for z in raw.T],
                            np.broadcast_to(state,(len(ids),3))])
    assert np.isfinite(design).all()
    return ids,state,design


def weekly_examples(m):
    starts=np.array([s.entry for s in m.months])
    begin=[];end=[];states=[];labels=[];design=[]
    for i in range(starts[0],len(m.dates)-21,5):
        month=m.months[starts.searchsorted(i,side='right')-1]
        ids,state,x=features(m,month,i-1)
        if state is None:
            continue
        r=np.log(m.execution[i+21,month.reps[ids]]/m.execution[i,month.reps[ids]])
        p=ranks(r)
        if np.isfinite(p).sum()<8:
            continue
        history=np.full((len(m.families),x.shape[1]),np.nan,dtype=np.float32)
        y=np.full(len(m.families),np.nan,dtype=np.float32)
        history[ids]=x;y[ids]=p
        begin.append(m.dates[i]);end.append(m.dates[i+21]);states.append(state);labels.append(y);design.append(history)
    return pd.DatetimeIndex(begin),pd.DatetimeIndex(end),np.stack(states),np.stack(labels),np.stack(design)


def scenarios(history,labels,states,ids,current):
    # The 32 selected weeks are compared for this particular family.
    take=[0,1,3,6,8]
    dstate=states-current[0,-3:]
    dstate[:,2]/=2.9
    common=np.mean(dstate**2,axis=1)
    neighbors=np.full((len(ids),min(32,len(labels))),-1,dtype=int)
    probs=np.zeros((len(ids),2))
    for j,f in enumerate(ids):
        mask=np.isfinite(labels[:,f])
        available=np.flatnonzero(mask)
        past=labels[available,f]
        dist=np.mean((history[available,f][:,take]-current[j,take])**2,axis=1)+common[available]
        nearest=available[np.argsort(dist,kind='stable')[:32]]
        neighbors[j,:len(nearest)]=nearest
        for c,test in enumerate((lambda x:x>=.75,lambda x:x<.25)):
            prior=(12+test(past).sum())/(48+len(past))
            probs[j,c]=(12*prior+test(labels[nearest,f]).sum())/(12+len(nearest))
    return probs[:,0]-.25*probs[:,1],neighbors


def fit_tree(history,labels):
    x=[];y=[];mass=[]
    for sample,pct in zip(history[-156:],labels[-156:],strict=True):
        obs=np.isfinite(pct)
        outcome=np.where(pct[obs]>=.75,2,np.where(pct[obs]<.25,0,1))
        x.append(sample[obs]);y.append(outcome);mass.append(np.full(obs.sum(),1/obs.sum()))
    weights=np.concatenate(mass)
    clf=HistGradientBoostingClassifier(learning_rate=.07,max_iter=45,max_leaf_nodes=7,min_samples_leaf=60,
        l2_regularization=8,early_stopping=False,random_state=7101)
    clf.fit(np.vstack(x),np.concatenate(y),sample_weight=weights/weights.mean())
    np.testing.assert_array_equal(clf.classes_,[0,1,2])
    return clf
