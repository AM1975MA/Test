"""Rigenerazione del ranking locale e delle coppie ET182 in ciascuna metà."""
import os,sys,inspect,warnings
from pathlib import Path
import numpy as np,pandas as pd
ROOT=Path.cwd()
KEY=sys.argv[1]
P=ROOT/'W17/privato'
B=P/KEY
B.mkdir(exist_ok=True)
sys.path.insert(0,str(ROOT/'W10'))
from ranking import feature,rank
FAM=pd.read_csv(P/'universo.csv',keep_default_na=False)
def patch(s,u,v):
 assert s.count(u)==1,u
 return s.replace(u,v)
# W10 Ridge. Ogni gruppo di training scade a j+21, distanza minima cinque sedute.
def retrain(m,raw,keep):
 d=pd.DatetimeIndex(raw['dates'])
 grid=pd.DatetimeIndex(np.load('tmp/prices_'+m+'.npz')['dates'])
 o=d.get_loc(grid[0])
 hs=np.flatnonzero(~grid.to_period('M').duplicated())[:-1]+1+o
 members=np.flatnonzero(keep);x=np.log(raw['close'][:,members])
 hist=[];pairs=[];betas=[];times=[];last=-1;ix=[]
 for h in hs:
    for j in hs[(hs>last)&(hs+26<=h)]:
        last=j
        ok,F,_=feature(x[j-127:j]);y=x[j+21]-x[j];a=ok&np.isfinite(y)
        if a.sum()<=10:continue
        b=F[a]-F[a].mean(0)
        hist.append((b.T@b/a.sum(),b.T@rank(y[a])/a.sum(),j+21))
    if len(hist)<12:continue
    G=np.mean([v[0] for v in hist],0);u=np.mean([v[1] for v in hist],0)
    ok,F,_=feature(x[h-127:h]);beta=np.array([np.linalg.solve(G+t*np.eye(9),u) for t in [.1,.01,1.]])
    order=np.argsort(-np.where(ok[:,None],F@beta.T,-np.inf),axis=0,kind='stable')[:2].T
    assert ok[order].all() and hist[-1][2]<=h-5
    pairs.append(members[order]);betas.append(beta);times.append([h,hist[-1][2],len(hist)]);ix.append(h-o)
 ix=np.array(ix);pairs=np.array(pairs)
 with np.load(ROOT/'W10'/f'{m}_fit.npz') as z:
    np.testing.assert_array_equal(ix,z['I'])
    if KEY=='FULL':
        np.testing.assert_array_equal(pairs,z['pair'])
        np.testing.assert_allclose(betas,z['betas'],rtol=0,atol=1.e-10)
 np.savez_compressed(B/f'{m}_ridge.npz',I=ix,pair=pairs,betas=betas,timing=times)
 return ix,pairs.copy()
s=(ROOT/'W16/nomi.py').read_text()
s=s[s.index("os.chdir('D2')"):]
s=patch(s,"rows=[]",'''src=patch(src,"full=np.ones((1,n),bool)","full=keep[None,:]")
src=patch(src,"  js,cs,_=cluster_sample(ha,avail)","  js,cs,_=cluster_sample(ha,avail & keep) if prefix=='W' else (np.array([],int),np.array([],int),None)")
src=patch(src,"  if prefix=='M' and k>=start:","  avail=avail & keep\\n  if prefix=='M' and k>=start:")
rows=[]''')
s=patch(s," for prefix in ['W','M']:",""" tab=FAM[FAM.market==m]
 np.testing.assert_array_equal(names.to_numpy(),tab.ticker.to_numpy())
 keep=tab[KEY].to_numpy(bool) if KEY!='FULL' else np.ones(len(tab),bool)
 for prefix in ['W','M']:""")
s=patch(s,'dict(sel.__dict__,B=B','dict(sel.__dict__,keep=keep,B=B')
s=patch(s," with np.load('../W10/'+m+'_fit.npz') as z:ix=z['I'];pairs=z['pair']"," ix,pairs=retrain(m,raw,keep)")
s=patch(s,'    assert eligible[pairs[r]].all()','    eligible &= keep\n    assert eligible[pairs[r]].all()')
s=patch(s,'    print(m,prefix,flush=True)',"""    for typ in ['D','NO_CLUSTER']:
        with np.load(B/f'{prefix}_{m}_{typ}.npz') as ar:
            chosen=ar['plan'][0,:,:2].astype(int)
            assert keep[chosen[chosen<len(keep)]].all()
            if KEY=='FULL':
                with np.load(ROOT/'W16'/f'{prefix}_{m}_{typ}.npz') as ref:
                    for part in ar.files:np.testing.assert_equal(ar[part],ref[part])
    print(m,prefix,flush=True)""")
exec(s)
