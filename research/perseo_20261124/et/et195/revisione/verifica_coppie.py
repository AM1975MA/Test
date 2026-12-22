"""Revisione ET195, esclusione TR degli azionari oro/argento.
Da lab: python ../helper/controlli195/verifica_coppie.py
Non importa il selettore ET195. Accetta gli scambi proposti F7 come input fisso.
"""
import os
for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'): os.environ[k]='1'
from pathlib import Path
from functools import lru_cache
from hashlib import sha256
import warnings
import pandas as pd
import numpy as np
from scipy.cluster.hierarchy import linkage,fcluster
from scipy.spatial.distance import pdist

def table(path):
    return pd.read_csv(path,float_precision='round_trip')

def stack(files):
    return pd.concat([table(f) for f in files],ignore_index=True)

def clusters(y,valid):
    # Complete linkage, restituisce gruppi singoli anche per strumenti senza storia.
    good=np.flatnonzero(valid & (np.isfinite(y).sum(0)>=100) & (np.nanstd(y,axis=0,ddof=1)>1.e-6))
    result=np.arange(len(valid))+len(valid)
    if len(good)>=8:
        ix=sorted(good,key=lambda j:sha256(np.nan_to_num(y[:,j],nan=1.e9).tobytes()).digest())
        u=y[:,ix].T
        u=np.nan_to_num(u-np.nanmean(u,axis=1,keepdims=True))
        dist=pdist(u/np.linalg.norm(u,axis=1,keepdims=True),'sqeuclidean')*.5
        result[ix]=fcluster(linkage(dist,method='complete'),t=.20,criterion='distance')-1
    return result

def review():
    root=Path('inputs/Perseo_F29/frozen')
    data=np.load(root/'corrette/TR.npz')
    op,cl,vol=[data[k] for k in ['open','close','volume']]
    names=pd.Index(data['names'])
    dates=pd.DatetimeIndex(data['dates'])
    size=len(names)
    patch=stack(['prova/data/d_variazioni.csv','prova/data/d_ottobre_locale.csv']).query("market=='TR' and uso=='scambi'")
    i,j=dates.get_indexer(pd.to_datetime(patch.day)),names.get_indexer(patch.ticker)
    assert len(i)==91 and min(min(i),min(j))>=0 and np.isnan(cl[i,j]).all()
    for z,col in zip([op,cl,vol],['open','close','volume']): z[i,j]=patch[col]
    prices=np.load('tmp/prices_TR.npz')
    days=pd.DatetimeIndex(prices['dates'])
    assert dates[dates.get_loc(days[0]):][:len(days)].equals(days)
    metadata=table(root/'project/u64/results/CATALOGO_TR.csv').set_index('isin').loc[names]
    families=metadata.family.values
    assert metadata.family.notna().all()
    assert np.array_equal(families,table('tmp/families_TR.csv').set_index('ticker').loc[names].ident.values)
    sectors=table('tmp195/mappa_TR.csv').set_index('ticker').loc[names].settore
    remove=(sectors=='oro_argento').to_numpy()
    assert remove.sum()==8
    print('TR oro e argento',metadata.product_name[remove].to_list(),flush=True)
    mask=np.load('tmp/mask_TR.npy')[np.r_[70:100,170:200,270:300]]
    sample=np.vstack((mask,np.ones(size,dtype=bool))) & ~remove[None,:]
    proposal=np.load('tmp195/scambi_TR.npy')[1]
    plans=table('et12/dati/piani.csv').query("market=='TR' and date < '2026-11-02'").reset_index(drop=True)
    assert (plans.known<plans.date).all()
    indices=days.get_indexer(pd.to_datetime(plans.date))
    assert np.array_equal(indices,np.where(prices['events'][:-1])[0])
    ranks=stack((root/'project/u76/results/TR').glob('CANDIDATI_*.csv.gz'))
    assert (ranks.known<ranks.date).all() and (ranks.score_date<ranks.date).all()
    ranks=ranks[ranks.eligible & ranks['rank'].notna() & ranks.ticker.isin(names)].sort_values(['rank','ticker'])
    fc=stack(Path('et119/out').glob('forecast*.gz')).query("market=='TR'")
    forecast={k:g.set_index('ticker').loc[names] for k,g in fc.groupby(fc.date.str[:7])}
    assert all(len(v)==size and v.ok.notna().all() for v in forecast.values())
    logp=np.log(cl)
    daily=logp-np.roll(logp,1,axis=0)
    daily[0]=np.nan
    limited=np.log(op/np.roll(cl,1,axis=0)).clip(-.1,.1)+np.log(cl/op).clip(-.1,.1)
    output={b:np.zeros((91,len(plans),14)) for b in 'DN'}
    output.update({b:np.zeros((91,len(days)),dtype='uint8') for b in 'dn'})
    start=plans.date.ge('2024-01-02').to_numpy()
    for e in reversed(range(len(plans))):
        row=plans.iloc[e]
        if pd.isna(row.a):
            for b in 'DN': output[b][:,e,:2]=size
            continue
        k=indices[e]
        stop=indices[e+1] if e+1<len(plans) else len(days)
        h=dates.get_loc(days[k])
        u,v,m,n=names.get_indexer([row.origin_a,row.origin_b,row.a,row.b])
        assert min(u,v,m,n)>=0
        early=row.date<'2022-01-03'
        ym=row.date[:7]
        rr=names.get_indexer(ranks.loc[ranks.date.str.startswith(ym),'ticker'])
        avail=np.isfinite(cl[h-1]) & (np.isfinite(daily[h-126:h]).sum(0)>=100)
        pred=sign=np.full(size,np.nan)
        if ym in forecast:
            fr=forecast[ym]
            avail=fr.ok.to_numpy(bool,copy=True)
            pred,sign=fr.p.to_numpy(),fr.sign.to_numpy()
        cid=clusters(daily[h-126:h],avail & ~remove)
        if early:avail[[u,v,m,n]]=True
        rank=dict(zip(rr,range(len(rr))))
        adv=np.nan_to_num(np.nanmedian(cl[h-63:h]*vol[h-63:h],axis=0))
        order=np.asarray(sorted(np.flatnonzero(avail & ~remove),key=lambda j:(rank.get(j,np.inf),-adv[j],j)))
        @lru_cache(None)
        def risk(pair):
            x=daily[h-63:h+stop-k-1,list(pair)].T
            win=np.lib.stride_tricks.sliding_window_view(x,63,axis=1)
            common=np.isfinite(win).all(0)
            win=np.where(common,win,np.nan)
            demean=np.nan_to_num(win-np.nanmean(win,axis=2,keepdims=True))
            first,second=demean/np.linalg.norm(demean,axis=2,keepdims=True)
            corr=np.sum(first*second,axis=1)
            corr[common.sum(1)<45]=np.nan
            return corr[0],corr<.7
        @lru_cache(None)
        def weight(pair):
            history=limited[h-63:h,list(pair)]
            history=history[np.isfinite(history).all(1)]
            gap=np.sum(history[:,0]-history[:,1])
            return .5 if len(history)<50 or abs(gap)<1e-12 else (1 if gap<0 else 2)/3
        for r,include in enumerate(sample):
            valid=include & avail
            allowed=order[include[order]]
            top=set()
            for j in rr:
                if include[j]:
                    top.add(families[j])
                    if len(top)==10:break
            def protected(pair):
                confirmed=all(families[j] in top for j in pair)
                veto=not confirmed and np.isfinite(row.trend) and risk(pair)[0]>=.8
                return confirmed,veto
            donors=[j if valid[j] else next((a for a in allowed if families[a]==families[j]),None) for j in (u,v)]
            for branch in 'DN':
                picks=donors.copy()
                for pos in [0,1]:
                    if picks[pos] is not None:continue
                    other=picks[1-pos]
                    if other is None:picks[pos]=allowed[0]
                    else:
                        choices=allowed[families[allowed]!=families[other]]
                        prefer=choices[cid[choices]!=cid[other]] if branch=='D' or early else choices
                        picks[pos]=prefer[0] if prefer.size else choices[0]
                pair=tuple(picks)
                w=weight(pair)
                same=pair==(u,v)
                suggest=tuple(proposal[r,e])
                applied=same and min(suggest)>=0 and all(valid[j] for j in suggest) and not protected(suggest)[1]
                if applied:pair=suggest
                a,b=pair
                assert valid[a] and valid[b] and a!=b
                cf,reserve=protected(pair)
                changes=logp[h-1,[a,b]]-logp[h-1-np.array([21,63,126])][:,[a,b]]
                comp=changes[:,0]-changes[:,1]
                w2=w
                if np.isfinite(comp).all() and np.all(comp[[0,2]]*(w-.5)>0):
                    w2=.75 if w>.5 else .25
                output[branch][r,e]=[a,b,w,w2,reserve,same,applied,cf,pred[a],pred[b],sign[a],sign[b],*changes[1]]
                output[branch.lower()][r,k:stop]=risk(pair)[1]
        if e%20==0:print('ricostruito fino a',row.date,flush=True)
    observed=np.load('tmp195/coppie_TR_1.npz')
    base=np.load('tmp195/coppie_TR_0.npz')
    np.testing.assert_array_equal(observed['ix'],indices)
    for branch in 'DNdn':
        data=output[branch]
        bad=~np.isclose(data,observed[branch],rtol=0,atol=1.e-12,equal_nan=True)
        print(branch,'celle verificate',data.size,'scarti',bad.sum())
        if bad.any():print(np.argwhere(bad)[:8],data[bad][:8],observed[branch][bad][:8])
        if branch.islower():continue
        original=base[branch][:,start,:2].astype(int)
        after=data[:,start,:2].astype(int)
        direct=remove[original].any(2)
        diff=(original!=after).any(2)
        changed=~(np.sort(original,2)==np.sort(after,2)).all(2)
        print(branch,'cambiamenti principali (diretti, tot, diversi al netto ordine, tot catalogo)',direct.sum(),diff.sum(),changed.sum(),diff[-1].sum())
        assert not remove[after].any() and np.all(diff[direct])
        for j in np.flatnonzero(diff[-1]):
            print(plans.date[start].iloc[j],names[original[-1,j]].tolist(),'=>',names[after[-1,j]].tolist())
    for k,data in output.items():np.testing.assert_allclose(data,observed[k],rtol=0,atol=1.e-12,equal_nan=True)
if __name__=='__main__':
    with warnings.catch_warnings():
        warnings.simplefilter('ignore',RuntimeWarning)
        review()
