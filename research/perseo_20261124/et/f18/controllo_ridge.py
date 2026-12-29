"""Seconda implementazione del fit, soluzione diretta dei minimi quadrati penalizzati sui dati impilati."""
import warnings
import numpy as np,pandas as pd
from pathlib import Path
assert __debug__
warnings.filterwarnings('ignore',category=RuntimeWarning)
def standard(y):
    r=pd.DataFrame(y).rank(method='average')
    return ((r/r.mean(0)-1)*np.sqrt(3)).fillna(0.).to_numpy()
def verifica(m):
    base=Path('tmp8/data')
    with np.load(f'sim8/{m}_mercato.npz') as z:mo,days,o,ok,bm=[z[k] for k in ('mo','days','op','ok','bm')]
    with np.load(base/f'Perseo_F29/frozen/corrette/{m}.npz') as raw:
        k=np.searchsorted(raw['dates'],days)
        log=np.log(raw['close'])
    mask=np.load(f'sim14/{m}_filtro.npz')['ammessi']
    tab=pd.read_csv(base/'W17/privato/universo.csv',keep_default_na=False).query("market==@m")
    perm=['FULL']+[f'{j:02}{a}' for j in range(1,16) for a in 'AB']
    z=[]
    for t,b in enumerate(mo[:-1]):
        p=log[k[b]-126:k[b]+1];r=p[1:]-p[:-1]
        valid=mask[t]&np.isfinite(p[-1])&(np.isfinite(r).sum(0)>=100)
        valid[int(bm)]=False
        f=np.stack([*(p[-1]-p[-1-i] for i in [5,21,63,126]),np.nanstd(r[-21:],0),np.nanstd(r,0),
            p[-1]-np.nanmax(p[-63:],0),np.sqrt(np.nanmean(np.minimum(r,0)**2,0)),np.mean(r[-63:]>0,0)],1)
        z.append((valid,f))
    for g in perm:
        y0=dict(np.load(f'sim18/{m}_{g}_fit.npz'))
        keep=True if g=='FULL' else tab[g].to_numpy(bool)
        matrices=[];dates=[];diff=0.;scdiff=0.;count=0
        for t,(valid,f) in enumerate(z):
            sl=slice(*y0['ends'][t:t+2]);ids=np.flatnonzero(valid&keep)
            np.testing.assert_array_equal(ids,y0['ids'][sl])
            x=standard(f[ids]) if len(ids) else np.empty((0,9))
            train=np.flatnonzero(mo[np.array(dates,int)+1]+5<=mo[t]+1)
            if len(train)>=12 and len(x)>=10:
                for j in [0,1]:
                    w=2.**((np.array(dates)[train]-t)*j/6.);w/=w.sum()
                    a=np.concatenate([matrices[d]*np.sqrt(wt) for d,wt in zip(train,w)]+[np.c_[np.sqrt(.1)*np.eye(9),np.zeros(9)]])
                    bet=np.linalg.lstsq(a[:,:9],a[:,9],rcond=None)[0]
                    e=abs(bet-y0['beta'][t,j]).max()
                    e2=abs(x@bet-y0['scores'][sl,j]).max()
                    assert max(e,e2)<1e-10
                    diff=max(diff,e);scdiff=max(scdiff,e2);count+=1
            r=y0['y'][sl];ii=np.isfinite(r)
            if ii.sum()>=10:
                a=x[ii];matrices.append(np.column_stack([a-a.mean(0),standard(r[ii])])/np.sqrt(ii.sum()))
                dates.append(t)
        yield dict(area=m,gruppo=g,stime=count,max_beta=diff,max_score=scdiff)
rows=[]
for m in ['TR','USA','EU']:
    rows.extend(verifica(m));print(m,'ok',flush=True)
d=pd.DataFrame(rows);assert len(d)==93
print(d.stime.sum(),d.max_beta.max(),d.max_score.max())
d.to_csv('f18/risultati/controllo_ridge.csv',index=False)
