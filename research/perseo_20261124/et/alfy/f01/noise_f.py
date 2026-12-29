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
def trial(seed):
    a=panel(simulate(np.random.SeedSequence(42,spawn_key=(seed,))))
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
            result.append((seed,h,k,len(path),np.mean(np.array(path)[:,0,j]),sr[j]))
    return result
def digest():
    return {str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in (Path('models.py'),Path('noise_f.py'),R/'noise.csv',R/'seeds.csv',Path('PIANO.md'))}
def green():
    require()
    a=json.loads((R/'noise_gate.json').read_text())
    if not a['pass'] or a['hashes']!=digest():raise ValueError('noise')
if __name__=='__main__':
    require()
    with ProcessPoolExecutor(5) as pool:
        out=[]
        for i,r in enumerate(pool.map(trial,range(100))):
            out.extend(r)
            if i%10==9:print(i+1,flush=True)
    b=pd.DataFrame(out,columns=['seed','H','model','dates','IC','Sharpe'])
    b.to_csv(R/'seeds.csv',index=False)
    assert np.isfinite(b[['IC','Sharpe']]).all().all() and len(b)==1600
    a=[]
    for (h,m),d in b.groupby(['H','model']):
        assert sorted(d.seed)==list(range(100)) and (d.dates==len(np.arange(504,1008-h-1,h))).all()
        if m=='oracle':
            assert d.IC.min()>.99 and ttest_1samp(d.Sharpe,0).pvalue<.05 and d.Sharpe.mean()>0
            continue
        for col in ['IC','Sharpe']:
            t,p=ttest_1samp(d[col],0)
            a.append([h,m,col,d[col].mean(),t,p])
    g=pd.DataFrame(a,columns=['H','model','metric','mean','t','p'])
    assert len(g)==28 and np.isfinite(g.p).all()
    g['p_holm']=holm(g.p)
    g.to_csv(R/'noise.csv',index=False)
    ok=bool(g.p_holm.min()>.05)
    (R/'noise_gate.json').write_text(json.dumps({'pass':ok,'replicas':100,'tests':28,'p_min':g.p.min(),'holm_min':g.p_holm.min(),'hashes':digest()},indent=2)+'\n')
    print(ok,g.nsmallest(3,'p').to_string(index=False))
    green()
