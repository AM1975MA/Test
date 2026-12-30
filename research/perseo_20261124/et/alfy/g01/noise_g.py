"""Recheck every score on the fixed 00 seeds. Never reads market data."""
from models import *
from src.noise import simulate
from src.pipeline import panel,section,outcomes
from src.gates import require
from concurrent.futures import ProcessPoolExecutor
from scipy.stats import ttest_1samp
import pandas as pd
import json,hashlib
from pathlib import Path
R=Path('results')
LEVELS=(100000,250000,500000,1000000,5000000)
def trial(pair):
    seed,level=pair
    raw=simulate(np.random.SeedSequence(42,spawn_key=(seed,)))
    # Same random paths for every threshold, separate deterministic size buckets.
    raw['volume']=np.rint(raw['volume']*np.geomspace(.04,8,64)).astype(int)
    raw['asset_class']=np.full(raw['volume'].shape,'')
    C['adv_min']=level
    a=panel(raw)
    cache={}
    result=[]
    for h in (5,21):
        rows={}
        path=[]
        for fit,test in folds(h,1008):
            assert fit[-1]+1+h+h<test[0] and len(fit)>=5
            for t in np.r_[fit,test]:
                if t not in rows:
                    if t not in cache:cache[t]=section(a,t)
                    s=cache[t]
                    rows[t]=s['X'],outcomes(a,t,h,s),s['momentum']
            estimates=score(rows,fit,test)
            for t in test:
                y=rows[t][1][:,0]
                z=np.column_stack([estimates[t],y])
                assert len(y)>=10 and np.isfinite(z).all()
                ic=icmat(z,y)
                sel=np.argsort(z,axis=0,kind='stable')[-10:]
                path.append([ic,y[sel].mean(axis=0)])
        r=np.array(path)[:,1]
        sr=r.mean(axis=0)/r.std(axis=0,ddof=1)*np.sqrt(252/h)
        for j,k in enumerate(names+['oracle']):
            result.append((level,seed,h,k,len(path),np.mean(np.array(path)[:,0,j]),sr[j]))
    return result

import os
def prereq():
    import noise_f
    from gate_f import validate
    wd=os.getcwd()
    try:
        os.chdir('../f01')
        noise_f.green()
        assert validate()==json.loads(Path('results/gate01F.json').read_text())
    finally:os.chdir(wd)
def fingerprints():
    return {str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in (Path('PIANO.md'),Path('noise_g.py'),Path('../f01/models.py'),R/'noise.csv',R/'seeds.csv')}
def green():
    prereq()
    j=json.loads((R/'noise_gate.json').read_text())
    if not j['pass'] or j['hashes']!=fingerprints():raise RuntimeError('noise or fingerprint')
if __name__=='__main__':
    prereq()
    out=[]
    with ProcessPoolExecutor(5) as pool:
        for i,d in enumerate(pool.map(trial,[(k,l) for k in range(100) for l in LEVELS])):
            out.extend(d)
            if i%25==24:print(i+1,flush=True)
    b=pd.DataFrame(out,columns=['adv','seed','H','model','dates','IC','Sharpe'])
    assert len(b)==8000 and np.isfinite(b[['IC','Sharpe']]).all().all()
    b.to_csv(R/'seeds.csv',index=False)
    g=[]
    for (lev,h,m),d in b.groupby(['adv','H','model']):
        assert sorted(d.seed)==list(range(100)) and (d.dates==len(np.arange(504,1008-h-1,h))).all()
        if m=='oracle':
            assert d.IC.min()>.99 and ttest_1samp(d.Sharpe,0).pvalue<.05 and d.Sharpe.mean()>0
            continue
        for col in ['IC','Sharpe']:
            t,p=ttest_1samp(d[col],0)
            g.append([lev,h,m,col,d[col].mean(),t,p])
    a=pd.DataFrame(g,columns=['adv','H','model','metric','mean','t','p'])
    assert len(a)==140 and np.isfinite(a.p).all()
    a['p_holm']=holm(a.p)
    a.to_csv(R/'noise.csv',index=False)
    q={'pass':bool(a.p_holm.min()>.05),'replicas':100,'tests':140,'p_min':a.p.min(),'holm_min':a.p_holm.min(),'hashes':fingerprints()}
    (R/'noise_gate.json').write_text(json.dumps(q,indent=2)+'\n')
    print(q)
    green()
