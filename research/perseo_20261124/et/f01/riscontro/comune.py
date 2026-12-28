from pathlib import Path
import numpy as np,pandas as pd,os,zipfile,io,itertools,hashlib,sys
from multiprocessing import get_context
P=Path(__file__).resolve().parent
Q=P/'out';Q.mkdir(exist_ok=True)
root=P.parent
pan=root/'panel';pan.mkdir(exist_ok=True)
inputs=root/'input'/'ETF'
areas=['TR','USA','EU']
groups=['FULL']+['%02d%s'%(i,g) for i in range(1,16) for g in 'AB']
pairs=list(itertools.product(areas,groups))
def par(fn):
    with get_context('fork').Pool(int(os.getenv('JOBS',3))) as pool:
        return pool.map(fn,pairs,chunksize=1)
def save(x,k,cols=None):
    if type(cols)==str:cols=cols.split()
    pd.DataFrame(x,columns=cols).to_csv(Q/(k+'.csv'),index=False,float_format='%.11g')
def arc(n):return zipfile.ZipFile(inputs/f'Perseo_W{n}.zip')
def verify(n):
    f=inputs/f'Perseo_W{n}.zip'
    with open(f,'rb') as a:h=hashlib.file_digest(a,'sha256').hexdigest()
    assert h+'  '+f.name in (P/'input.sha256').read_text()
def get(z,job,what='run',fields=None):
    m,g=job
    n=Path(z.filename).stem.split('_')[-1]
    with np.load(io.BytesIO(z.read(f'{n}/privato/{what}_{g}_{m}.npz'))) as ar:
        return {k:ar[k] for k in (fields or ar.files)}
def metric(v,d):
    y=(d[-1]-d[0]).days/365.2425
    rr=v[...,1:]/v[...,:-1]-1;dd=100*(v/np.maximum.accumulate(v,-1)-1.)
    cagr=100*((v[...,-1]/v[...,0])**(1/y)-1);loss=dd.min(-1)
    ds=np.minimum(0.,rr);risk=np.sqrt((ds*ds).mean(-1))
    return np.stack([cagr,loss,cagr/-loss,rr.mean(-1)*np.sqrt(252)/risk],axis=-1)
def score(v,d):
    a=metric(v,d)[:,2:].clip(-5,5)
    return a[:,0]+.5*a[:,1]
def sig(x):return hashlib.sha256(x.tobytes()).hexdigest()
def compare(x,y): np.testing.assert_allclose(x,y,rtol=0,atol=2e-8)
