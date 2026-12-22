"""Controprova del calcolo ET200 da sorgenti ORIG, aperture D2 e punteggi ET199."""
import sys
import pandas as pd,numpy as np
from scipy.stats import spearmanr
sys.path.insert(0,'et182')
from select182 import carica,ranks,metadata
monthly=pd.read_csv('tmp200/segnale_mesi.csv')
blocks=pd.read_csv('et200/out/segnale_blocchi.csv')
rng=np.random.default_rng(20261226)
ix=((rng.integers(34,size=(4000,6,1))+np.arange(6))%34).reshape(4000,-1)[:,:34]
checks=0
for area in ['TR','EU','USA']:
    raw=carica(area)
    names=pd.Index(raw['names'])
    family=pd.factorize(metadata(area).loc[names].family)[0]
    np.testing.assert_array_equal(family,pd.read_csv(f'tmp/families_{area}.csv').family)
    orig=ranks(area,family,names)
    days=pd.DatetimeIndex(raw['dates'])
    z=np.load(f'tmp200/ordine_{area}.npz');h=np.load(f'tmp198/adattivo_{area}.npz')
    np.testing.assert_array_equal(z['dates'],h['dates'])
    prev={};boot={}
    count=h['count']; op=raw['open']
    for t,stamp in enumerate(pd.DatetimeIndex(z['dates'])):
        k=days.get_loc(stamp)
        ordered=orig[str(stamp.date())[:7]]
        first=dict()
        for code in ordered:first.setdefault(family[code],code)
        roster=list(first)
        mature=[q for q in roster if count[t,q]>=12]
        score=h['score'][t]
        sorted_s=np.sort(score[mature])
        lo=sorted_s.searchsorted(score[mature]);hi=sorted_s.searchsorted(score[mature],side='right')
        p=np.full(len(score),np.nan);p[mature]=(lo+hi)/(2*len(mature))
        np.testing.assert_allclose(p[family],z['p'][t],atol=1.e-14,rtol=0.)
        new=roster.copy()
        changed=set()
        for i in range(len(roster)-1):
            if i in changed:continue
            if p[roster[i]]<p[roster[i+1]]:
                new[i],new[i+1]=roster[i+1],roster[i]
                changed.add(i+1)
        continuous=[q for i,q in sorted(enumerate(roster),key=lambda x:x[0]+5*max(0.,1-2*p[x[1]]))]
        for j,seq in enumerate([roster,new,continuous]):
            b='ABC'[j]
            ref=monthly[(monthly.area==area)&(monthly.filtro==b)&(monthly.data==str(stamp.date()))].iloc[0]
            m=np.full(len(score),-1);m[seq]=np.arange(len(seq))
            np.testing.assert_array_equal(m[family],z['order'][j,t])
            rep=np.array([first[q] for q in seq])
            r=op[k+20,rep]/op[k,rep]-1.
            valid=np.isfinite(r)
            ic=spearmanr(-np.arange(len(r))[valid],r[valid]).statistic
            turnover=np.nan if b not in prev else 1-len(set(seq[:10])&prev[b])/10
            prev[b]=set(seq[:10])
            np.testing.assert_allclose([ic,np.nanmean(r[:10])-np.nanmedian(r),turnover],[ref.IC,ref.extra10,ref.turnover10],atol=1.e-12,rtol=0.)
            checks+=1
    for b in 'ABC':
        rows=monthly[(monthly.area==area)&(monthly.filtro==b)]
        for col in ['IC','turnover10','extra10','IR_IC']:
            if col=='IR_IC':
                x=rows.IC.to_numpy()[ix]; est=x.mean(1)/x.std(1,ddof=1)
            else:est=np.nanmean(rows[col].to_numpy()[ix],1)
            if b=='A':boot[col]=est
            else:
                r=blocks[(blocks.area==area)&(blocks.filtro==b)&(blocks.misura==col)].iloc[0]
                np.testing.assert_allclose(np.quantile(est-boot[col],[.025,.975]),[r.p025,r.p975],atol=1e-11,rtol=0.)
    print(area,'OK')
assert checks==306
print('306 graduatorie e 24 intervalli verificati.')
