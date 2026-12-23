"""Esporta righe e colonne reali delle matrici. Solo visualizzazione, non modifica previsioni."""
import os
for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):os.environ[k]='1'
import numpy as np,pandas as pd,sys
from network import unit
def matrix(m,t,full=False):
    a=np.load('priv2/'+m+'.npz');q=np.load('privP/'+m+'_data.npz')
    j=t+21;d=q['cut'][j]
    ids=q['ids'][q['ptr'][j]:q['ptr'][j+1]]
    names=a['names'][ids]
    r=np.diff(np.log(q['c'][d-181:d-60,ids]),axis=0)
    active=np.isfinite(r).sum(0)>=100
    z=np.zeros_like(r);fit=r[:,active];mu=np.nanmean(fit,0);sig=np.nanstd(fit,0);keep=sig>1.e-8
    active[active]=keep
    z[:,active]=np.nan_to_num((r[:,active]-mu[keep])/sig[keep]).clip(-6,6)
    train=z-z.mean(0)
    res=train-train[:,active].mean(1,keepdims=True)
    mask=a['X'][:,-1]==t
    assert np.array_equal(a['X'][mask,1],ids)
    a2=(a['bits'][-1,mask]&(1<<list(a['groups']).index('A2_dec')))!=0
    idx=np.arange(len(ids)) if full else np.flatnonzero(active&a2)[:8]
    out={0:unit(train[:,idx]).T@unit(train[:,idx])}
    for l in [1,5]:out[l]=unit(res[l:,idx]).T@unit(res[:-l,idx])
    return a['dates'][t],names[idx],out
if __name__=='__main__':
    if len(sys.argv)>1:
        m=sys.argv[1];t=int(sys.argv[2])
        assert m in ['TR','USA','EU'] and 0<=t<34
        date,names,mat=matrix(m,t,True)
        np.savez_compressed(f'privP2/matrice_{m}_{date}.npz',names=names,C0=mat[0],C1=mat[1],C5=mat[5])
    else:
        rows=[]
        for m in ['TR','USA','EU']:
            date,names,mat=matrix(m,33)
            for lag,z in mat.items():
                for i,ni in enumerate(names):
                    for j,nj in enumerate(names):
                        rows.append(dict(m=m,date=date,lag=lag,target=ni,source=nj,corr=z[i,j],asym=z[i,j]-z[j,i]))
        pd.DataFrame(rows).to_csv('privP2/matrices.csv',index=False,float_format='%.10g')
