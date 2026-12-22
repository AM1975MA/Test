"""Verifica di ammissibilità delle proposte F7 e delle coppie, da lab."""
import numpy as np
import pandas as pd

groups=('integro oro_argento materiali tecnologia finanziari energia industria salute comunicazioni '
        'discrezionali essenziali utilities immobiliare semiconduttori banche').split()
nested={2:'oro_argento',3:'semiconduttori',4:'banche'}

def masks(area):
    families=pd.read_csv(f'tmp/families_{area}.csv')
    labels=pd.read_csv(f'tmp195/mappa_{area}.csv')
    assert labels.ticker.equals(families.ticker) and not labels.settore.isna().any()
    assert labels.settore.groupby(families.family).nunique().max()==1
    n=len(labels)
    sample=np.load(f'tmp/mask_{area}.npy')
    full=np.vstack([sample[70:100],sample[170:200],sample[270:300],np.ones(n,bool)])
    for h,sector in enumerate(groups):
        removed=labels.settore.isin([sector,nested.get(h)]).to_numpy()
        if h and not removed.any():continue
        yield h,full & ~removed

def verify(area):
    F=np.load(f'tmp195/scambi_{area}.npy')
    alltests=pairs=proposals=0
    for h,valid in masks(area):
        n=valid.shape[1]
        f=F[h]
        i,j=np.where(f[:,:,0]>=0)
        assert np.all(f[i,j,1]>=0) and np.all(valid[i[:,None],f[i,j]])
        assert np.array_equal(f[:,:,0]<0,f[:,:,1]<0)
        proposals+=len(i)
        plans=np.load(f'tmp195/coppie_{area}_{h}.npz')
        for b in 'DN':
            obj=plans[b][:,:,:2]
            ids=obj.astype(int)
            assert np.array_equal(ids,obj) and ids.min()>=0 and ids.max()<=n
            assert np.array_equal(ids[:,:,0]==n,ids[:,:,1]==n)
            i,j=np.where(ids[:,:,0]!=n)
            assert np.all(valid[i[:,None],ids[i,j]])
            assert np.all(ids[i,j,0]!=ids[i,j,1])
            m=plans[b][:,:,6]==1
            assert np.array_equal(ids[m],f[m])
            pairs+=len(i)
        alltests+=1
    print(area,'universi',alltests,'proposte F7',proposals,'coppie D e N',pairs)
if __name__=='__main__':
    for area in ['USA','EU','TR']:verify(area)
