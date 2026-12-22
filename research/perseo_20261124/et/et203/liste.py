from pathlib import Path
import numpy as np,pandas as pd
T=Path('tmp203');T.mkdir(exist_ok=True)
for m in ('TR','EU','USA'):
 p=np.load(f'tmp202b/lista_{m}.npz');b=p['scelta'];mask=p['mask'];ks=p['ks'];s=p['sospesa'];q=p['Q']
 full=np.ones((5,*b.shape[1:]),bool);full[1]=b[2]
 ix=np.searchsorted(ks,np.arange(ks[0],b.shape[1]),side='right')-1
 full[4,ks[0]:]=q[ix]
 perm=full.copy();perm[1]=mask[2];perm[4,ks[0]:]&=~s[ix,None]
 assert (perm[1]<=perm[4]).all() and (full[1]<=full[4]).all()
 np.savez_compressed(T/f'lista_{m}.npz',scelta=full,mask=perm,tickers=p['tickers'],dates=p['dates'],ks=ks,sospesa=s)
