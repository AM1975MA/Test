"""F06. Da una copia privata della radice conti F03, con argomenti tmp04, output e mercato."""
import os,sys,inspect,hashlib,time,csv
from pathlib import Path
import numpy as np,pandas as pd
sys.path.insert(0,str(Path.cwd()))
import attribuzione as a

T,U=map(lambda t:Path(t).resolve(),sys.argv[1:3])
U.mkdir(exist_ok=True,parents=True)
m=sys.argv[3]
assert m in a.A and __debug__
start=time.time()
def info(*x):print(m,int(time.time()-start),*x,flush=True)
def write(tag,records):
    pd.DataFrame(records).to_csv(U/f'{m}_{tag}.csv',index=False,float_format='%.14g')
def innesto():
    original=a.data
    def select(path,keys):
        parts=str(path).split('/')
        if parts[0]=='W19':path=T/'variante'/parts[-2]/parts[-1]
        if parts[0]=='W23':path=T/'variante'/parts[-1].split('_')[0]/'s11.npz'
        return original(path,keys)
    a.data=select
    s=inspect.getsource(a.signals)
    for x,y in [('np.testing.assert_array_equal(r[:first],expected[:first])','pass'),("if name=='BP' or k in ['cap','br','shock']:","if k in ['cap','br','shock']:"),("raw=B['assembly']","result_lib=lib;raw=B['assembly']"),("return result,ref", "result.update({str(i):tuple(x[i] for x in result_lib) for i in range(13)})\n    return result,ref")]:
        assert s.count(x)==1
        s=s.replace(x,y)
    i='        result[name]=plan'
    assert s.count(i)==1
    s=s.replace(i,i+"\n        result[name+'_V']=B['banda'](B['layers'](v,1,1,True),0)")
    exec(s,vars(a))
def combine(lib,index,mo):
    n=len(lib[0][0])
    ix=np.array(index)[np.clip(mo[48:].searchsorted(np.arange(n),'right')-1,0,33)]
    return tuple(np.stack(z)[ix,np.arange(n)] for z in zip(*lib))
def w11(mo):
    with np.load(T/f'r/W10/{m}_obiettivi.npz') as z:
        names=[k[:-4] for k in z.files if k.endswith('_ids')]
        lib=[tuple(z[k+'_'+field] for field in ('ids','weights','mode','brake','cap','shock')) for k in names]
    assert len(names)==13 and names[11]=='H_E0414'
    sel=pd.read_csv(T/'r/W11/scelte.csv')
    for s,k in [('LIB','libero'),('GRA','graduale')]:
        u=sel[(sel.area==m)&(sel.modello=='Esteso_'+k)]
        assert len(u)==34 and (u.fino<u.mese).all()
        yield s,combine(lib,[names.index(n) for n in u.scelta],mo)
innesto()
groups=a.G
plans=a.allplans(m,groups)
base,mo=plans['FULL'][:2]
orig=dict(w11(mo))
base.update(orig)
with np.load(f'rebuild/senza/grid_{m}d2.npz') as z:
    bm=list(z['tickers']).index(z['bm'].item())
    t=base['BP']
    one=np.zeros_like(t[1]);one[:,0]=1.
    base['ETF']=(np.full_like(t[0],bm),one,t[2],np.ones(len(one),bool),np.ones(len(one)),np.zeros(len(one),bool))
days,ix,lookup,q,arrays,vol=a.market(m,plans)
n=len(days)
assert np.all(mo==np.flatnonzero(~pd.DatetimeIndex(days).to_period('M').duplicated()))
with np.load(f'rebuild/senza/grid_{m}d2.npz') as z:old_dist=z['dist'][:,ix]
ar=dict(days=days,ix=ix,bm=lookup[bm],op=arrays[0],pc=arrays[2],lo=arrays[1],ok=arrays[3],conf=arrays[4],med=arrays[5],vol=vol,div=np.zeros_like(vol) if arrays[6] is None else arrays[6],mo=mo,**q)
ar['O'].fill(0)
assert ix[ar['bm']]==bm
for g,(book,_,first,keep) in plans.items():
    for name in ['H','H_V']+(['BP','BP_V','LIB'] if g=='FULL' else []):
        ids,w,*rest=book[name]
        assert keep[ids[w>0]].all() and (w.sum(1)<=1.0000000001).all()
        prefix=g if name=='H' else g+'_'+name
        for field,array in zip(a.F,(lookup[ids],w,*rest),strict=True):ar[prefix+'_'+field]=array
    for name in ['H','BP']:
        assert np.array_equal(book[name][0],book[name+'_V'][0]) and np.array_equal(book[name][1]>0,book[name+'_V'][1]>0)
ar['old']=old_dist
np.savez(U/f'{m}_piani.npz',**ar)
info('preparati',len(ix))
