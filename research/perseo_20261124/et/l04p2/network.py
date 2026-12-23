"""L04P2. Generazione sulle sole finestre storiche. Indici dei vicini locali alla rosa."""
import os
for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):os.environ[k]='1'
from pathlib import Path
import numpy as np,pandas as pd,subprocess
out=Path('privP2');out.mkdir(exist_ok=True)
def unit(z):
    a=z-z.mean(0)
    d=np.linalg.norm(a,axis=0)
    return np.divide(a,d,out=np.zeros_like(a),where=d>1e-10)
def choose(A,mask,threshold):
    # Il sort stabile seleziona il primo indice locale sui legami al limite.
    z=A.round(10);z[~mask]=-2
    z[z<=threshold]=-2
    ids=np.argsort(-z,axis=1,kind='stable')[:,:10]
    ok=np.take_along_axis(z,ids,axis=1)>threshold
    weights=np.where(ok,np.take_along_axis(A,ids,axis=1),0.)
    weights/=np.where(weights.sum(1,keepdims=True)>0,weights.sum(1,keepdims=True),1)
    return np.where(ok,ids,-1).astype('int32'),weights
def build(close,volume):
    assert len(close)==181 and len(volume)==40
    r=np.diff(np.log(close),axis=0)
    active=np.isfinite(r[:120]).sum(0)>=100
    z=np.zeros_like(r)
    fit=r[:120,active]
    mu=np.nanmean(fit,0);sig=np.nanstd(fit,0);keep=sig>1.e-8
    active[active]=keep
    z[:,active]=np.nan_to_num((r[:,active]-mu[keep])/sig[keep]).clip(-6,6)
    train=z[:120]-z[:120].mean(0);today=z[-40:]
    valid=active&(np.isfinite(r[-40:]).sum(0)>=36)
    trades=np.isfinite(r[-40:]).all(0)&(volume>0).all(0)
    e,u=np.linalg.eigh(train@train.T)
    V=(train.T@u[:,-6:-1])/np.sqrt(e[-6:-1])
    g=today@V@V.T-today*(V**2).sum(1)
    g[:,~active]=0.
    h=unit(train)
    rho=h.T@h
    ok=active[:,None]&active[None,:]&(np.abs(rho).round(10)<.95)
    np.fill_diagonal(ok,False)
    links=[choose(rho,ok,.20)]
    summary=[ok.sum(),(ok&(rho>.2)).sum(),rho[ok].mean()]
    res=train-train[:,active].mean(1,keepdims=True)
    for lag in (1,5):
        cr=unit(res[lag:]).T@unit(res[:-lag])
        asym=cr-cr.T
        links.extend([choose(asym,ok,.05),choose(-asym,ok,.05)])
        summary.extend([np.sum(ok&(asym>.05)),np.mean(np.abs(cr[ok]))])
    links=[links[i] for i in [0,1,3,2,4]]
    idx,w=[np.stack(v,1) for v in zip(*links)]
    assert np.all((idx==-1)|(idx!=np.arange(len(idx))[:,None,None]))
    assert (w[idx<0]==0).all()
    # La norma e la correlazione per le finestre da 20 giorni usano solo i 10 archi C.
    def local(z):
        f=unit(z).T
        return np.einsum('it,ijt,ij->i',f,f[idx[:,0]],w[:,0])
    shift=local(today[-20:])-local(today[:20])
    peer=np.einsum('tikj,ikj->tik',today[:,idx],w)
    series=np.concatenate([today[:,:,None],g[:,:,None],peer],axis=2)
    block=np.tanh(series.reshape(8,5,len(active),7).sum(1)/np.sqrt(5)).transpose(1,0,2)
    regular=valid&trades&(((w[:,:3]*trades[idx[:,:3]]).sum(2)>=.8-1.e-12).all(1))
    summary.extend([int(valid.sum()),int(regular.sum()),*((idx[:,:3]>=0).sum(2).mean(0))])
    return block[:,:,:5],block[:,:,5:],shift,valid,regular,idx,w,summary
def run(m):
    q=np.load(out.parent/'privP'/(m+'_data.npz'))
    c=q['c'];v=q['v'];ptr=q['ptr'];ids=q['ids'];cut=q['cut']
    ref=pd.read_csv('s3/time'+m+'.csv');assert np.array_equal(ref['first'],cut)
    rows=[]
    for j,d in enumerate(cut):
        ix=ids[ptr[j]:ptr[j+1]]
        a=build(c[d-181:d,ix],v[d-40:d,ix])
        rows.append(a[:-1])
        logs.append([m,j+3,ref.date[j],d,d-61,d-1,len(ix),*a[-1]])
    pack=dict(zip('seq rev shift valid regular idx w'.split(),[np.concatenate(z) for z in zip(*rows)]))
    np.savez_compressed(out/(m+'_net.npz'),**pack)
    print(m,len(pack['idx']),flush=True)
if __name__=='__main__':
    subprocess.run('sha256sum --quiet -c p2/input.sha256'.split(),check=True)
    logs=[]
    for m in ['TR','USA','EU']:run(m)
    pd.DataFrame(logs,columns='m j date cut last_fit last_signal n allowed edges0 rho_mean edges1 abs1 edges5 abs5 eligible regular degree0 degree1 degree5'.split()).to_csv('p2/net.csv',index=False,float_format='%.12g')
