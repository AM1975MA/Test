"""Revisione autonoma dopo il blocco delle previsioni, senza usare gli esiti
aggregati dell'elaborazione principale. Dalla radice di replica:
python -B s3/audit_score.py > s3/audit_score.txt
"""
import os
for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):
    os.environ[k]='1'
import numpy as np
import pandas as pd
import itertools,subprocess
from audit_time import data

def contrasts(ba):
    parts=np.zeros((*ba.shape[:-1],3))
    for order in itertools.permutations([0,1,2]):
        mask=0
        for i in order:
            new=mask+2**i
            parts[...,i]+=(ba[...,new]-ba[...,mask])/6
            mask=new
    np.testing.assert_allclose(ba[...,7]-50,parts.sum(axis=-1),atol=1.e-10)
    return np.concatenate([parts,(ba[...,7]-ba[...,16])[...,None]],axis=-1)

def accuracy(conf,counts):
    up=counts@conf[0]
    down=counts@conf[1]
    with np.errstate(divide='ignore',invalid='ignore'):
        return 50*(up[...,:-1]/up[...,[-1]]+down[...,:-1]/down[...,[-1]])

def audit_bands(conf,years):
    rng=np.random.default_rng(17206)
    omit=np.array([years!=yr for yr in (2024,2025,2026)]).astype(float)
    drops=contrasts(accuracy(conf,omit))
    print('TR cat punti di BA M S R MSR-meno-R_originale')
    print('Stime',*fmt(contrasts(accuracy(conf,np.ones(34)))))
    for j,d in enumerate(drops):print('Escluso',j+2024,*fmt(d))
    for L in (3,6):
        starts=rng.integers(34,size=(5000,(34+L-1)//L))
        counts=np.zeros((5000,34))
        for i in range(34):
            counts[np.arange(5000),(starts[:,i//L]+i%L)%34]+=1
        assert np.all(counts.sum(1)==34)
        z=contrasts(accuracy(conf,counts))
        print('Blocco',L,'non validi',*(~np.isfinite(z)).sum(axis=0))
        for q,band in zip(('inferiore','superiore'),np.nanpercentile(z,[.625,99.375],axis=0)):
            print('Blocco',L,q,*fmt(band))

def fmt(vals):
    return [f'{v:.8f}' for v in vals]

def audit(m):
    pr=dict(np.load(f'priv3/pred{m}.npz'))
    sub=dict(np.load(f'priv2/{m}.npz'))
    x=sub['X']
    a=np.load(f'et172/{m}20.npy',mmap_mode='r')[x[:,0].astype(int)]
    dates,names,o,c,v=data.prices(m)
    d=a[:,1].astype(int)
    ids=a[:,2].astype(int)
    months=x[:,-1].astype(int)
    years=pd.to_datetime(sub['dates']).year.to_numpy()
    np.testing.assert_array_equal(dates[d],pd.to_datetime(sub['dates'][months]))
    np.testing.assert_array_equal(ids,x[:,1])
    np.testing.assert_array_equal(a[:,9:12],pr['mgr'])
    np.testing.assert_array_equal(a[:,11],x[:,4])
    valid=(o[d,ids]>0)&(c[d+19,ids]>0)
    for k in range(20):valid&=v[d+k,ids]>0
    y=np.full(len(a),np.nan)
    y[valid]=c[d[valid]+19,ids[valid]]/o[d[valid],ids[valid]]-1
    np.testing.assert_allclose(y,np.expm1(a[:,8]),rtol=0,atol=1.e-12,equal_nan=True)
    event=(y>=.03)|(y<=-.03)
    assert np.array_equal(event,np.abs(np.expm1(a[:,8]))>=.03)
    q=pr['pq'][:,:,:,1]
    assert np.array_equal(q[:,0,0],q[:,1,0])
    calls=(q>=q[:,0,0,None,None]).reshape(len(y),16)
    calls=np.c_[calls,x[:,4]>=0,q[:,0,7]>=.5,q[:,1,7]>=.5,
                pr['msr'].sum(1)>=0,pr['mgr'].sum(1)>=0]
    assert calls[:,[0,8]].all()
    print(m,'gruppo n osservati estremi rialzi BA delle 8 maschere MSR poi MGR, R originale, MSR e MGR q>=0.5, somme MSR e MGR')
    for group in ('cat','common','A2_dec','O_dec','O_10','F7','senza9'):
        if group=='senza9':sel=~np.isin(ids,pr['axes'])
        else:sel=(sub['bits'][-1]&(1<<list(sub['groups']).index(group)))!=0
        keep=event&sel
        positive=y[keep]>.0
        right=calls[keep]==positive[:,None]
        # Le classi vengono separate dopo la selezione degli estremi.
        # Una media entro famiglia e poi tra famiglie per ciascun mese.
        def monthly(truth):
            mat=pd.DataFrame(np.c_[right&truth[:,None],truth].astype(float))
            fam=mat.groupby([months[keep],x[keep,2]]).mean()
            return fam.groupby(level=0).mean().reindex(range(34),fill_value=0.).to_numpy()
        conf=monthly(positive),monthly(~positive)
        ba=accuracy(conf,np.ones(34))
        print(m,group,sel.sum(),valid[sel].sum(),keep.sum(),positive.sum(),*fmt(ba))
        if m=='TR' and group=='cat':audit_bands(conf,years)
        if group=='cat':
            for j in (0,8):
                subba=np.r_[ba[j:j+8],ba[j:j+8],ba[16]]
                print(m,('MSR','MGR')[j//8],'contributi e scarto vs R originale',*fmt(contrasts(subba)))

if __name__=='__main__':
    if not __debug__:raise SystemExit('Non usare python -O')
    subprocess.run(['sha256sum','-c','--quiet','s3/locked.sha256'],check=True)
    for m in ['TR','EU','USA']:audit(m)
