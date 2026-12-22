"""Azioni USA. Trasposizione di Perseo F29 / project U46, U67 e U94.

Il benchmark è esterno al campione stimato. Ogni azione rappresenta una
famiglia. Si decide la seconda seduta del mese con dati fino alla prima.
"""
from hashlib import sha256
import pandas as pd
import numpy as np
from scipy.cluster.hierarchy import fcluster, linkage
from scipy.spatial.distance import pdist

def cluster_sample(returns,fresh):
    n = np.isfinite(returns).sum(axis=0)
    with np.errstate(invalid="ignore", divide="ignore"):
        ave = np.nansum(returns,axis=0)/n
        centered = returns-ave
        vol = np.sqrt(np.nansum(centered**2,axis=0)/np.maximum(n-1,1))
    ids = np.flatnonzero((n>=100)&(vol>1e-6)&fresh)
    if len(ids)<8:
        return ids,np.arange(len(ids)),vol[ids]
    # Sort by a signature of the known return history before deterministic linkage.
    # Hence a ticker rename or column permutation cannot break correlation ties.
    signatures = [sha256(np.nan_to_num(returns[:,j],nan=1e9).tobytes()).digest() for j in ids]
    order = sorted(range(len(ids)),key=signatures.__getitem__)
    ids = ids[order]
    z = np.nan_to_num(centered[:,ids],nan=0.)
    norm = np.linalg.norm(z,axis=0)
    dist = pdist((z/norm).T,metric="sqeuclidean")/2.
    labels = fcluster(linkage(dist,method="complete"),.20,criterion="distance")-1
    return ids,labels,vol[ids]


def scegli_coppia(ordine, punteggi, cluster):
    """Regola U46 per due posti, con graduatoria già ordinata e una riga per famiglia."""
    validi = [int(i) for i in ordine if cluster[i] >= 0 and np.isfinite(punteggi[i])]
    if len(validi) < 2:
        return (), "CASH_CLUSTER_INSUFFICIENTI"
    a, b = validi[:2]
    if cluster[a] != cluster[b]:
        return (a, b), "DUE_CLUSTER"
    for candidato in validi[2:12]:
        if cluster[candidato] != cluster[a] and punteggi[candidato] > 0:
            return (a, candidato), "SOSTITUITO_B"
    return (), "CASH_VETO"

FEATURES = ['mom6','mom12','resid6','high_rel','recent','peer','efficiency','atr']


def frame(dates, names, cal, o,h,l,c,v):
    # SPY is the last column of o, c only, for beta & active returns.
    bm = len(names)
    pieces=[]
    for z,day in enumerate(cal):
        k=dates.get_loc(day)
        if k<127:
            continue
        prices=c[k-127:k]
        dlog=np.diff(np.log(prices),axis=0)
        obs=np.isfinite(dlog).sum(axis=0)
        ids=np.flatnonzero(np.isfinite(prices[-1]) & (obs>=100))
        if bm not in ids or len(ids)<8:
            continue
        union=ids
        local,labels,_=cluster_sample(dlog[:,union],np.ones(len(union),bool))
        js=union[local]
        if bm not in js:
            continue
        cluster_bm=labels[js==bm][0]
        keep=js!=bm
        js,labels=js[keep],labels[keep]
        beta_window=dlog[:,js]
        market_return=dlog[:,bm,None]
        paired=np.isfinite(beta_window)&np.isfinite(market_return)
        xx=np.where(paired,market_return,np.nan)
        yy=np.where(paired,beta_window,np.nan)
        dx=xx-np.nanmean(xx,axis=0)
        beta=np.nansum(dx*(yy-np.nanmean(yy,axis=0)),axis=0)/np.maximum(np.nansum(dx**2,axis=0),1e-12)
        residual=yy-beta*xx
        residual6=np.nanmean(residual[:-21],axis=0)*np.sqrt(105)/(np.nanstd(residual[:-21],axis=0)+1e-4)
        rel=prices[:,js]/prices[:,bm,None]
        delta=prices[-1,js]/prices[0,js]-1
        high_rel=rel[-1]/np.nanmax(rel,axis=0)-1
        mom6=prices[-22,js]/prices[0,js]-1
        mom12=(c[k-22,js]/c[k-253,js]-1) if k>=253 else np.full(len(js),np.nan)
        mom252=(c[k-1,js]/c[k-253,js]-1) if k>=253 else np.full(len(js),np.nan)
        recent=prices[-1,js]/prices[-22,js]-1
        group=pd.DataFrame({'cluster':labels,'mom6':mom6})
        total=group.groupby('cluster').mom6.transform('sum')
        count=group.groupby('cluster').mom6.transform('count')
        peer=(total-group.mom6)/(count-1).replace(0,np.nan)
        tr=np.maximum.reduce([h[k-63:k,js]-l[k-63:k,js],abs(h[k-63:k,js]-c[k-64:k-1,js]),abs(l[k-63:k,js]-c[k-64:k-1,js])])
        atr=np.nanmean(tr[-14:],axis=0)/np.maximum(np.nanmean(tr,axis=0),1e-10)
        efficiency=np.nansum(yy[-63:],axis=0)/(np.nansum(abs(yy[-63:]),axis=0)+1e-10)
        g=pd.DataFrame(dict(ticker=names[js],cluster=labels,bm_cluster=cluster_bm,positive=delta>0,
            mom6=mom6,mom12=mom12,resid6=residual6,high_rel=high_rel,recent=recent,
            peer=peer.to_numpy(),efficiency=efficiency,atr=atr,mom252=mom252))
        g['family']=g.ticker
        g['market_on']=k>=200 and c[k-1,bm]>np.nanmean(c[k-200:k,bm])
        # Training and attribution targets are kept out of all feature and eligibility calculations.
        g['date']=day
        g['known']=dates[k-1]
        g['end']=cal[z+1] if z+1<len(cal) else pd.NaT
        g['ret']=np.nan
        g['bm_ret']=np.nan
        if z+1<len(cal):
            q=dates.get_loc(cal[z+1])
            g['ret']=o[q,js]/o[k,js]-1
            g['bm_ret']=o[q,bm]/o[k,bm]-1
        pieces.append(g)
    return pd.concat(pieces,ignore_index=True)


def fit(data):
    ranks=data.groupby('date')[FEATURES].rank(pct=True).fillna(.5)-.5
    x=np.column_stack([np.ones(len(ranks)),ranks.to_numpy()])
    y=(data.ret-data.bm_ret).clip(-.20,.20).to_numpy()
    gram=np.zeros((x.shape[1],x.shape[1]))
    rhs=np.zeros(x.shape[1])
    sums=[]
    for day,ix in data.groupby('date').indices.items():
        obs=ix[np.isfinite(y[ix])]
        if len(obs)>=8:
            a=x[obs]
            sums.append((data.end.iloc[ix[0]],a.T@a/len(a),a.T@y[obs]/len(a)))
    sums.sort(key=lambda t:t[0])
    p=0
    data['forecast']=np.nan
    audit=[]
    penal=np.diag([0.]+[.04]*len(FEATURES))
    for day,ix in data.groupby('date').indices.items():
        while p<len(sums) and sums[p][0]<day:
            gram+=sums[p][1]
            rhs+=sums[p][2]
            p+=1
        if p>=24:
            coeff=np.linalg.solve(gram/p+penal,rhs/p)
            data.loc[ix,'forecast']=x[ix]@coeff
            audit.append(dict(date=day,last_training_end=sums[p-1][0],training_months=p,
                              **dict(zip(['intercept',*FEATURES],coeff))))
    return data,pd.DataFrame(audit)


