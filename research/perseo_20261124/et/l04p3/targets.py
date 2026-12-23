"""Solo valutazione secondaria, archivio originario EQ17. Dalla radice."""
from pathlib import Path
import numpy as np,pandas as pd,io,zipfile,hashlib,subprocess
subprocess.run("sha256sum --quiet -c p3/locked.sha256".split(),check=True)
def archive(file,hash):
    assert hashlib.file_digest(open(file,'rb'),'sha256').hexdigest()==hash
    return zipfile.ZipFile(file)
a=archive('eq17/ETF/Perseo_EQ17_dati.zip','05142ac6d4a1d5fa2c470c77e8be6eff2a3c18c7ba1d67233ce99f95405252b8')
b=archive('data/ETF/Perseo_Q_Ricerca_20261213.zip','471e5d18a6345011ade99afd95a7310bcfb863fd8f9ec456bfa41ec9f6e7d424')
for m in ['TR','USA','EU']:
    q=np.load('privP/'+m+'_data.npz');r=np.load('priv2/'+m+'.npz')
    f=np.load(io.BytesIO(a.read('pannelli/'+m+'.npz')))
    g=np.load(io.BytesIO(b.read('inputs/Perseo_F29/frozen/corrette/'+m+'.npz')))
    for names in [f['names'],g['names']]:np.testing.assert_array_equal(names,r['names'])
    days=g['dates'][q['cut'][21:,None]+np.arange(20)]
    ii=pd.Index(f['dates']).get_indexer(days.ravel()).reshape(34,20)
    assert ii.min()>=0 and np.all(np.diff(ii,axis=1)==1)
    np.testing.assert_array_equal(f['dates'][ii],days)
    j=r['X'][:,1].astype(int);t=r['X'][:,-1].astype(int)
    o=f['open'][ii[t,0],j].astype(float);c=f['close'][ii[t,-1],j].astype(float)
    ok=(f['volume'][ii[t],j[:,None]]>0).all(1)&(o>0)&(c>0)
    y=np.divide(c,o,out=np.full(len(j),np.nan),where=ok)-1
    np.savez_compressed('privP3/eq'+m+'.npz',y=y,dates=days)
