"""ET135. Reorder the monthly forecasts. This file reads no realised labels."""
from fractions import Fraction
from pathlib import Path
import numpy as np
import pandas as pd
import gzip,hashlib,math
KDIR=Path('et135/lock');OUT=Path('et135/out')
KEY=['market','date']; M=['USA','EU','TR']
BASE=['R','I','ORIG','L07','ET90']
NEW=['D','G','F','DG','DF','GF','DGF','X','DI']
ALL=BASE+NEW
def rd(p):return pd.read_csv(p,float_precision='round_trip')
def many(prefix):
    lines=Path('et131/inputs.sha256').read_text().splitlines()
    files=sorted(x.split('  ')[1] for x in lines if x.split('  ')[1].startswith('et119/out/'+prefix+'_'))
    assert files and all(Path(p).is_file() for p in files)
    return pd.concat([rd(p) for p in files],ignore_index=True)
def write(t,path):
    pd.DataFrame(t).to_csv(path,index=False,float_format='%.17g')
def base():
    a=many('forecast');a['row']=np.arange(len(a))
    g=a[a.ok&a.rep].copy()
    assert len(g)==58030 and not g.duplicated(KEY+['family_id']).any()
    for path in ('et132/lock/orders.csv.gz','et132/b/orders.csv.gz'):
        v=rd(path);assert np.array_equal(g.row,v.row)
        g=g.merge(v,on='row',validate='1:1')
    v=rd('et134/b/first10.csv')
    g=g.merge(v,on='row',how='left',validate='1:1')
    assert (g.I.notna()==(g.R<=10)).all()
    g['I']=g.I.fillna(g.R).astype(int)
    return g
def depth(p):
    n=len(p);assert n>=20 and np.isfinite(p).all()
    if np.ptp(p)==0:return n,float(n)
    x=np.maximum(p-np.mean(p),0.)
    eff=x.sum()**2/np.sum(x*x)
    return max(10,min(n,math.ceil(eff))),eff
def rerank(e,o,limit,recover,fuse):
    active=(e<=limit)|((o<=2)&recover)
    ix=np.flatnonzero(active)
    if fuse:
        # Exact rationals avoid new tie-breaking effects.
        ranked=np.array(sorted(ix,key=lambda i:(-Fraction(int(e[i]+o[i]+2),int((1+e[i])*(1+o[i]))),e[i])))
    else:ranked=ix[np.lexsort((e[ix],e[ix]*o[ix]))]
    tail=np.flatnonzero(~active)
    order=np.r_[ranked,tail[np.argsort(e[tail])]]
    result=np.empty(len(e),int);result[order]=np.arange(1,len(e)+1)
    assert np.array_equal(result<=active.sum(),active)
    return result
def by_orig(rank,o):
    h=np.flatnonzero(rank<=10);s=rank.copy()
    s[h[np.argsort(o[h])]]=np.arange(1,11)
    assert np.array_equal(rank<=10,s<=10)
    return s
def run():
    frames=[];log=[]
    for (m,t),g in base().groupby(KEY):
        n=len(g);e=g.ET90.to_numpy();o=g.ORIG.to_numpy();p=g.p.to_numpy()
        target=np.arange(1,n+1)
        assert np.array_equal(np.argsort(e),np.lexsort((g.position,-p)))
        assert np.array_equal(np.argsort(o),np.argsort(g.position))
        assert np.array_equal(g.R,rerank(e,o,20,False,False))
        assert np.array_equal(g.I,by_orig(g.R.to_numpy(),o))
        k,eff=depth(p)
        out=dict(row=g.row.to_numpy())
        for model in NEW:
            limit=n if model=='X' else k if 'D' in model else 20
            out[model]=(by_orig(out['D'],o) if model=='DI' else rerank(e,o,limit,'G' in model,'F' in model))
            assert np.array_equal(np.sort(out[model]),target)
        for model in BASE:assert np.array_equal(np.sort(g[model]),target)
        log.append(dict(market=m,date=t,n=n,K=k,effective=eff,orig2_out20=((o<=2)&(e>20)).sum(),
                 orig2_outK=((o<=2)&(e>k)).sum(),hash=hashlib.sha256(np.array(list(out.values()),dtype='<i4').tobytes()).hexdigest()))
        frames.append(pd.DataFrame(out))
    z=pd.concat(frames).sort_values('row')
    assert len(log)==174 and z.row.is_unique and len(z)==58030
    (KDIR/'orders.csv.gz').write_bytes(gzip.compress(z.to_csv(index=False).encode(),mtime=0))
    write(log,KDIR/'clock.csv')
    print(len(z),len(log),len(NEW)*len(z))
    print(pd.DataFrame(log).groupby('market').K.describe())
if __name__=='__main__':run()
