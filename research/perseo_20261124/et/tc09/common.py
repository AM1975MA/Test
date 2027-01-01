"""Funzioni condivise di Perseo per le prove TC."""
import numpy as np,pandas as pd,sys,json,hashlib
from pathlib import Path
assert __debug__
P=Path('private');R=Path('tc/results')
P.mkdir(exist_ok=True);R.mkdir(exist_ok=True)
areas=['TR','USA','EU']
scens=['c1','c2','s1','s2']
seed=20270101
def write(rows,f):
    pd.DataFrame(rows).to_csv(R/(f+'.csv'),index=False,float_format='%.12g')
def req(n,items):
    files={}
    for i,(key,(tool,args)) in enumerate(items.items()):
        f=P/f'{n}_{i}.json'
        f.write_text(json.dumps(dict(name='workflow.run_'+tool,arguments=args),allow_nan=False,separators=(',',':')))
        files[key]=str(f)
    (P/f'{n}_map.json').write_text(json.dumps(files))
def answers(n):
    files=json.loads((P/f'{n}_map.json').read_text())
    out=json.loads((P/f'{n}_out.json').read_text())
    assert files.keys()==out.keys()
    write([dict(id=k,sha256=hashlib.sha256(Path(f).read_bytes()).hexdigest(),
                release=out[k].get('_method',{}).get('release',''),errore=out[k].get('error','')) for k,f in files.items()],n+'_audit')
    return out
def nav(m,sc,k):
    with np.load(f'g5priv/{m}_FULL_G5E.npz') as z:y=z[sc+k]
    assert y[0]==10000 and y.min()>0 and np.isfinite(y).all()
    return y
def ret(y):return y[1:]/y[:-1]-1
def dates(m):
    with np.load(f'data/sim8/{m}_mercato.npz') as z:return pd.DatetimeIndex(z['days']),z['mo']
def bands(x,L,rep=4999):
    # Blocchi circolari di identica origine per le serie confrontate. Vuoti conservati.
    x=np.asarray(x,float);n=len(x);rng=np.random.default_rng(seed)
    y=np.nan_to_num(x);ok=np.isfinite(x)
    avg=np.nanmean(x,axis=0)
    def cs(a):return np.vstack([np.zeros((1,x.shape[1])),np.cumsum(np.vstack([a,a]),0)])
    starts=rng.integers(0,n,(rep,(n+L-1)//L));ends=starts+L
    ends[:,-1]=starts[:,-1]+(n-1)%L+1
    def totals(a):
        s=cs(a);return np.concatenate([(s[b]-s[a]).sum(1) for a,b in zip(np.array_split(starts,40),np.array_split(ends,40))])
    count=totals(ok);samples=totals(y)/np.where(count>0,count,np.nan)
    se=np.nanstd(samples,0,ddof=1);z=(samples-avg)/np.where(se>1e-14,se,np.inf)
    mx=np.nanmax(abs(z),1);q=np.nanquantile(mx,.95)
    return avg,avg-q*se,avg+q*se,(1+(mx[:,None]>=abs(avg/np.maximum(se,1e-14))).sum(0))/(rep+1),np.sum(count>0,0)
