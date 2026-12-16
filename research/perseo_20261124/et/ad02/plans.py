"""AD02. Construct every plan without accessing future outcomes."""
import os,sys,copy
from pathlib import Path
for k in ('MKL_NUM_THREADS','OPENBLAS_NUM_THREADS','OMP_NUM_THREADS'):os.environ[k]='1'
HOME=Path(__file__).resolve().parent
WORK=Path(os.environ['AD02_ROOT']).resolve()
sys.path.insert(0,str(WORK/'et28'))
import diversi as D
import numpy as np,pandas as pd
OUT=HOME/'out';OUT.mkdir(exist_ok=True)
MARKETS=D.M
RULES=['UNICA','E14','Solo','SoloCap','Equal2','V80','V80Raw','EqualNames','RoleWeights','KOnly','V70','V90']
SCENARIOS=['base','cost','lag','joint','intere','no_primo_stop']
MONTHS=pd.period_range('2022-01','2026-10',freq='M').astype(str)
def save(x,name):
    f=pd.DataFrame(x);f.to_csv(OUT/(name+'.csv'),index=False,float_format='%.13g')
    return f
def panel(c):
    with np.load(WORK/'et20/dati'/(c.m+'.npz'),allow_pickle=False) as t:
        days=pd.DatetimeIndex(t['dates']).get_indexer(c.days)
        ix=pd.Index(t['names']).get_indexer(c.q['tickers'][:-2])
        assert min(ix)>=0 and min(days)>=0
        cl=t['close'][np.ix_(days,ix)]
    return np.log(np.where(cl>0,cl,np.nan))
def vote(logs,market,date):
    # logs is a physically truncated block through yesterday's close.
    assert len(logs)==64
    r=np.diff(logs,axis=0)
    good=np.isfinite(r)
    mask=good[:,:2].all(1)
    pool=[0,1]
    hist=mask.sum()>=50
    for j in range(2,len(good.T)):
        if (mask&good[:,j]).sum()>=50:
            mask &= good[:,j];pool.append(j)
    votes=np.zeros(r.shape[1],dtype=int)
    if hist:
        x=r[mask][:,pool]
        n=len(x);g=np.random.default_rng([20261216,MARKETS.index(market),int(date.strftime('%Y%m%d'))])
        starts=g.integers(n,size=(2000,(n+4)//5))
        idx=(starts[:,:,None]+np.arange(5))%n
        idx=idx.reshape(2000,-1)[:,:n]
        # Counts of the sampled dates remove ordering effects within a sample.
        rep=np.zeros((2000,n),float)
        np.add.at(rep,(np.arange(2000)[:,None],idx),1.)
        winners=np.argmax(rep@x,axis=1)
        votes[pool]=np.bincount(winners,minlength=len(pool))
        assert votes.sum()==2000
    return votes,mask,np.isin(np.arange(len(votes)),pool),good.sum(0),not hist
def pick(votes,threshold):
    ix=np.argsort(-votes,kind='stable')
    k=int(np.searchsorted(np.cumsum(votes[ix]),threshold*20)+1)
    chosen=ix[:k]
    v=np.zeros(len(votes));v[chosen]=votes[chosen]/votes[chosen].sum()
    assert k==np.count_nonzero(v) and votes[chosen].sum()>=threshold*20
    return v
def native(b,k):
    n=min(len(b.li),int(k))
    return np.r_[D.weights(n,b.w),np.zeros(len(b.li)-n)]
def mix(b,raw,cap):
    base=native(b,2)
    ref=np.sqrt(base@b.cov@base)
    vol=np.sqrt(raw@b.cov@raw)
    scale=min(1.,ref/vol) if cap and vol>0 else 1.
    assert abs(raw.sum()-1)<1e-10 and raw.min()>=0 and (not cap or scale*vol<=ref+1e-10)
    return scale,vol,ref
def build(m):
    c=D.setup(m);logs=panel(c)
    rows=[];proposals=[];meta=[];previous=-1
    for b in c.blocks:
        date=c.days[b.k]; first=b.mi!=previous
        tag=dict(market=m,date=date,month=MONTHS[b.mi],main=first)
        assert date.strftime('%Y-%m')==tag['month'] and b.k>=64
        hist=logs[b.k-64:b.k,b.li]
        votes,mask,keep,count,fall=vote(hist,m,date)
        names=c.q['tickers'][b.li]
        assert len(set(names))==len(names)
        for j,s in enumerate(names):
            rows.append(dict(**tag,role=j+1,ticker=s,eligible=keep[j],valid=count[j],wins=votes[j]))
        meta.append(dict(**tag,first_close=c.days[b.k-64],last_close=c.days[b.k-1],n=len(names),
                   eligible=keep.sum(),common=mask.sum(),fallback=fall,archive_fallback=c.meta[b.mi]['fallback'],
                   n_gap_blocks=np.sum(np.diff(np.flatnonzero(mask))>1),ordinary_weight=b.w))
        previous=b.mi
        a=native(b,2);one=native(b,1)
        w={i:pick(votes,i) if not fall else a for i in [70,80,90]}
        v=w[80];k=np.count_nonzero(v)
        raw=[a,a,one,one,np.r_[.5,.5,np.zeros(len(v)-2)],v,v,(v>0)/k,np.sort(v)[::-1],native(b,k),w[70],w[90]]
        for rule,h in zip(RULES,raw,strict=True):
            factor,vol,ref=mix(b,h,rule not in ['UNICA','E14','Solo','V80Raw'])
            sel=h>0
            proposals.append(dict(**tag,rule=rule,k=sel.sum(),names='|'.join(names[sel]),
                 weights='|'.join(format(p,'.17g') for p in h[sel]),roles='|'.join(map(str,np.flatnonzero(sel)+1)),
                 factor=factor,risk_before=vol*np.sqrt(252),risk_ref=ref*np.sqrt(252),
                 effective=1/(h@h),cor_equiv=1/(h@b.cor@h),outside=h[2:].sum(),favorite=h[0],second=h[1]))
    return rows,proposals,meta
def main():
    a=[build(m) for m in MARKETS]
    for j,n in enumerate(['votes','plans','coverage']):
        x=save([v for t in a for v in t[j]],n)
        print(n,len(x))
    assert len(x)==194 and x.main.sum()==174
    assert (x.last_close<x.date).all()
    print(x.groupby('market')[['eligible','common','fallback','archive_fallback']].agg(['min','sum']))
if __name__=='__main__':main()
