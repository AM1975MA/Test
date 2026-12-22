"""Trasposizione azionaria delle coppie ET201. Eseguire da lab con python -B stock/ranking.py."""
import os
for key in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):
    os.environ[key]='1'

import argparse
from functools import lru_cache
from pathlib import Path
import numpy as np
import pandas as pd

from ranking_m6 import parents, propose
from ranking_u94 import cluster_sample, frame, fit, scegli_coppia

DEST=Path("tmpstock")
START='2024-01-01'


def stratify(sector,nrep=20,seed=206001):
    rng=np.random.default_rng(seed)
    n=len(sector)
    masks=np.zeros((nrep+1,n),bool)
    masks[0]=True
    groups=[np.flatnonzero(sector==s) for s in np.unique(sector)]
    quota=np.array([.80*len(g) for g in groups])
    keep=round(.8*n)
    for mask in masks[1:]:
        count=np.floor(quota).astype(int)
        order=np.lexsort((rng.random(len(groups)),count-quota))
        count[order[:keep-count.sum()]]+=1
        for g,k in zip(groups,count):
            mask[rng.choice(g,k,replace=False)]=True
        assert mask.sum()==keep
    return masks


def initial(logc,k):
    # Unicamente durante l'avvio, prima dei 24 mesi maturati richiesti da U94.
    r=np.diff(logc[k-64:k],axis=0)
    z=np.zeros(logc.shape[1])
    for h,w,low,n in [(21,.35,.008,16),(63,.65,.014,50)]:
        sigma=np.nanstd(r[-h:],axis=0,ddof=1)*np.sqrt(h)
        sigma[np.isfinite(r[-h:]).sum(0)<n]=np.nan
        z+=w*(logc[k-1]-logc[k-1-h])/np.maximum(low,sigma)
    return z


def orders(dates,names,cal,op,high,low,cl,vol,logc):
    panel,audit=fit(frame(dates,names,dates[cal],op,high,low,cl,vol))
    assert (panel.known<panel.date).all() and (audit.last_training_end<audit.date).all()
    roster={}; anchor={}
    for day,g in panel.groupby('date'):
        k=dates.get_loc(day)
        loc=names.get_indexer(g.ticker)
        assert np.min(loc)>=0
        cid=np.full(len(names),-1)
        cid[loc]=g.cluster
        score=np.full(len(names),np.nan)
        score[loc]=g.forecast
        if not np.isfinite(score).any():
            assert day<pd.Timestamp(START)
            score[loc]=initial(logc,k)[loc]
        valid=loc[np.isfinite(score[loc])]
        ranked=valid[np.lexsort((names[valid],-score[valid]))]
        anchor[k],_=scegli_coppia(ranked,score,cid)
        roster[k]=(ranked,cid)
    return roster,anchor,audit


def pack(dates,ix,masks,roster,anchors,swaps,logc,op,cl):
    n=logc.shape[1]
    T=len(dates)
    lr=np.diff(logc,axis=0,prepend=np.nan)
    mom=np.clip(np.log(op[1:]/cl[:-1]),-.1,.1)+np.clip(np.log(cl[1:]/op[1:]),-.1,.1)
    out={}
    for tag in ('D','N'):
        out[tag]=np.zeros((len(masks),len(ix),14))
        out[tag][:,:,:2]=n
        out[tag][:,:,2:4]=.5
        out[tag][:,:,8:12]=np.nan
        out[tag.lower()]=np.zeros((len(masks),T),np.uint8)
    for e,k in enumerate(ix):
        if not anchors[k]:
            continue
        end=ix[e+1] if e+1<len(ix) else T
        order,cluster=roster[k]
        origin=anchors[k]
        # ET201 rifà i cluster di sostituzione sull'universo di azioni disponibile.
        eligible=np.zeros(n,bool); eligible[order]=True
        ids,codes,_=cluster_sample(lr[k-126:k],eligible)
        cid=np.arange(n)+n;cid[ids]=codes
        mom63=logc[k-1]-logc[k-64]
        sl=lr[k-63:end-1]

        @lru_cache(None)
        def pair(a,b):
            r=sl[:,[a,b]]
            ok=np.isfinite(r).all(1)
            x,y=np.where(ok[:,None],r,0.).T

            def mov(t):
                s=np.r_[0.,np.cumsum(t)]
                return s[63:]-s[:-63]

            count=mov(ok)
            x1=mov(x);y1=mov(y)
            rho=(count*mov(x*y)-x1*y1)/np.sqrt((count*mov(x*x)-x1*x1)*(count*mov(y*y)-y1*y1))
            rho[count<45]=np.nan
            dif=logc[k-1,[a,b]]-logc[k-1-np.array([21,63,126])][:,[a,b]]
            return rho[0],(rho<.7).astype(np.uint8),dif[:,0]-dif[:,1]

        @lru_cache(None)
        def fav(a,b):
            r=mom[k-64:k-1][:,[a,b]]
            r=r[np.isfinite(r).all(1)]
            d=r[:,0].sum()-r[:,1].sum()
            return .5 if len(r)<50 or abs(d)<1e-12 else 2/3 if d>0 else 1/3

        for i,mask in enumerate(masks):
            opt=order[mask[order]]
            top=set(opt[:10])
            swap=swaps.get((i,k))
            for tag in ('D','N'):
                chosen=[x if mask[x] else -1 for x in origin]
                for t in (0,1):
                    if chosen[t]>=0:
                        continue
                    other=chosen[1-t]
                    alt=opt[opt!=other]
                    if other>=0 and tag=='D':
                        diff=alt[cid[alt]!=cid[other]]
                        if len(diff):
                            alt=diff
                    chosen[t]=alt[0]
                a,b=chosen
                same=(a,b)==origin
                wa=fav(a,b)
                applied=False
                if swap is not None and same:
                    j,h=swap
                    if i==0:
                        check=cluster
                    else:
                        # F7 guarda solo il sottoinsieme e SPY che resta esterno.
                        rr=np.diff(np.log(cl[k-127:k]),axis=0)
                        usable=np.r_[eligible&mask,True]
                        keep,groups,_=cluster_sample(rr,usable)
                        check=np.full(n+1,-1)
                        check[keep]=groups
                    if min(check[j],check[h])>=0 and check[j]!=check[h]:
                        if not (pair(j,h)[0]>=.8 and not {j,h}<=top):
                            a,b=j,h
                            applied=True
                rho,mode,cv=pair(a,b)
                cf={a,b}<=top
                # SPY ha sempre molto più dello storico di 10 mesi all'inizio del test.
                reserve=rho>=.80 and not cf
                wa2=.5+np.sign(wa-.5)*.25 if np.isfinite(cv).all() and min(cv[[0,2]]*np.sign(wa-.5))>0 else wa
                assert a!=b and mask[a] and mask[b]
                out[tag][i,e]=[a,b,wa,wa2,reserve,same,applied,cf,
                               np.nan,np.nan,np.nan,np.nan,mom63[a],mom63[b]]
                out[tag.lower()][i,k:end]=mode
    return out


def build(dates,names,sector,op,high,low,cl,vol):
    assert names.is_unique and dates.is_monotonic_increasing and dates.is_unique
    assert op.shape==cl.shape==(len(dates),len(names)+1)
    assert np.isfinite(op[:,-1]).all() and np.isfinite(cl[:,-1]).all()
    start=dates.searchsorted(START)
    cal=1+np.flatnonzero(~dates.to_period('M').duplicated())
    cal=cal[cal<len(dates)]
    assert np.all(dates[cal].to_period('M')==dates[cal-1].to_period('M'))
    ix=cal[cal>=start]
    masks=stratify(sector)
    logc=np.log(cl[:,:-1])
    with np.errstate(divide='ignore',invalid='ignore'):
        roster,anchors,audit=orders(dates,names,cal,op,high,low,cl,vol,logc)
        forecasts=parents(dates,names,op,cl,set(cal))
        swaps,log=propose(dates,names,op,cal,anchors,forecasts,masks)
        results=pack(dates,ix,masks,roster,anchors,swaps,logc,op,cl)
    results.update(ix=ix,cut=ix-1,start=start,mask=masks,tickers=names.to_numpy(dtype='U'))
    return results,audit,pd.DataFrame(log)


def compare(full,prefix,length):
    h=len(prefix['ix'])
    for key in ('D','N'):
        np.testing.assert_array_equal(full[key][:,:h],prefix[key])
        np.testing.assert_array_equal(full[key.lower()][:,:length],prefix[key.lower()])
    for key in ('ix','cut'):
        np.testing.assert_array_equal(full[key][:h],prefix[key])
    for key in ('mask','start','tickers'):
        np.testing.assert_array_equal(full[key],prefix[key])
    print(f'Prefisso verificato: {length} sedute, {h} decisioni, {len(prefix["mask"])} universi',flush=True)


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--prefix',default='2025-07-02')
    args=parser.parse_args()
    with np.load(DEST/'prezzi.npz') as data, np.load('tmp/prices_USA.npz') as bm:
        dates=pd.DatetimeIndex(data['dates'])
        names=pd.Index(data['tickers'])
        sector=data['sector']
        js=pd.DatetimeIndex(bm['dates']).get_indexer(dates)
        b=pd.Index(bm['tickers']).get_loc('SPY')
        assert js.min()>=0 and 'SPY' not in names
        extend=lambda key:np.column_stack([data[key],bm[key][js,b]])
        arrays=(extend('O'),data['H'],data['L'],extend('C'),data['volume'])
    results,audit,log=build(dates,names,sector,*arrays)
    if args.prefix:
        # Il campione si interrompe alla decisione. Le barre dello stesso giorno
        # vengono alterate per controllare che il piano sia indipendente da esse.
        t=dates.get_loc(args.prefix)+1
        assert t-1 in results['ix']
        arrays2=[a[:t].copy() for a in arrays]
        for a in arrays2:
            a[-1]*=np.random.default_rng(203).uniform(.55,1.55,size=a.shape[1])
        prefix,_,_=build(dates[:t],names,sector,*arrays2)
        compare(results,prefix,t)
    np.savez_compressed(DEST/'rank.npz',**results)
    audit.to_csv(DEST/'rank_u94.csv',index=False)
    log.to_csv(DEST/'rank_f7.csv',index=False)
    print('Eventi',len(results['ix']),'piani',len(results['mask']),
          'F7 attivi su universo completo',int(results['D'][0,:,6].sum()),
          'D e N discordi',np.any(results['D'][:,:,:2]!=results['N'][:,:,:2],axis=2).sum())


if __name__=='__main__':
    main()
