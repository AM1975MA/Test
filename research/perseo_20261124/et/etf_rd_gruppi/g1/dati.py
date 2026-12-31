"""Input e insiemi disgiunti per data. Chiamare dalla radice con i dati privati F26."""
from pathlib import Path
import numpy as np,pandas as pd,ctypes as ct,sys,time
assert __debug__
P=Path('gpriv')
groups=['FULL']+[f'{j:02}{a}' for j in range(1,16) for a in 'AB']
def data(m):
    with np.load(f'sim8/{m}_mercato.npz') as z:e={k:z[k] for k in ['op','ok','vol','days','med','bm','div','mo','pc']}
    with np.load(f'tmp8/data/Perseo_F29/frozen/corrette/{m}.npz') as ar:names=ar['names']
    t=pd.read_csv('tmp8/data/W17/privato/universo.csv')
    t=t[t.market==m].set_index('ticker').loc[names]
    f=pd.factorize(t.gruppo17)[0].astype('i')
    assert (f>=0).all() and len(f)==e['op'].shape[1]
    return e,f,t
def panel(e):
    op=e['op'];valid=e['ok'] & np.isfinite(op) & (op>0)
    turn=np.ascontiguousarray(np.where(valid & (e['vol']>0) & np.isfinite(e['vol']),op*e['vol'],0.))
    r=np.full_like(op,np.nan,order='C')
    with np.errstate(all='ignore'):
        r[1:]=np.where(valid[:-1]&valid[1:],np.log((op[1:]+e['div'][1:])/op[:-1]),np.nan)
    return r,turn
def build(e,f,members,hh,r,turn):
    n,N=r.shape;nf=int(f.max()+1);bm=int(e['bm'])
    fun=ct.CDLL(str(P.absolute()/'rete.so')).build
    fun.argtypes=[ct.c_int]*3+[ct.c_void_p]*8;fun.restype=ct.c_int
    op=np.ascontiguousarray(e['op']);members=np.ascontiguousarray(members,'uint8')
    assert r.flags.c_contiguous and turn.flags.c_contiguous and f.flags.c_contiguous
    X=np.zeros((len(hh),12,36))
    labels=np.full((len(hh),nf),-1,'i');ids=labels.copy();K=np.zeros(len(hh),int)
    for i,h in enumerate(hh):
        assert 66<=h<n
        args=(f,members,r[h-65:h],turn[h-25:h],op[h-1],X[i],labels[i],ids[i])
        K[i]=fun(N,bm,nf,*(a.ctypes.data for a in args))
        if not K[i]:labels[i]=-1;ids[i]=-1
    assert np.isfinite(X).all()
    return X,labels,ids,K
def outcomes(e,hh,labels,ids):
    # Solo dopo aver archiviato la composizione. Mancanti a rendimento nullo.
    T=len(hh);op=e['op'];div=e['div'].cumsum(0);ok=e['ok']
    p,q=np.where(ids>=0); j=ids[p,q];g=labels[p,q]
    assert (g>=0).all()
    def agg(v):return np.bincount(p*12+g,weights=v,minlength=T*12).reshape(T,12)
    den=agg(np.ones(len(g)));assert (den[den>0]>=3).all()
    A=np.zeros((T,12,3));M=A.copy()
    for c,(lag,H) in enumerate([(1,5),(2,5),(1,21)]):
        a=hh[p]+lag;b=a+H
        mature=b<len(op)
        a=np.minimum(a,len(op)-1);b=np.minimum(b,len(op)-1)
        valid=ok[a,j]&ok[b,j]&mature
        y=(op[b,j]+div[b,j]-div[a,j])/op[a,j]-1
        valid&=np.isfinite(y)
        A[:,:,c]=agg(np.where(valid,y,0.))/np.maximum(den,1)
        M[:,:,c]=agg((~valid)&mature)
    return A,M
def run(m):
    start=time.time()
    e,f,t=data(m);r,turn=panel(e)
    hh=np.arange(66,len(r)-6,5)
    for g in groups:
        use=np.ones(len(f),bool) if g=='FULL' else t[g].to_numpy(bool)
        X,L,I,K=build(e,f,use,hh,r,turn)
        Y,M=outcomes(e,hh,L,I)
        assert np.array_equal((I>=0).sum(1),X[:,:,32].sum(1))
        np.savez(P/(m+"_"+g+"_links.npz"),labels=L,ids=I)
        if g=='FULL':
            np.savez(P/(m+'_mappa.npz'),labels=L,ids=I,hh=hh)
            # Shock sui dati futuri in tre punti del calendario.
            for u in [75,160,262]:
                b=hh[u];rs=r.copy();ts=turn.copy()
                rs[b:]=.75;ts[b:]=1e8
                for a,c in zip(build(e,f,use,hh[[u]],rs,ts),(X,L,I,K)):
                    np.testing.assert_array_equal(a,c[[u]])
                del rs,ts
        np.savez(P/(m+'_'+g+'.npz'),X=X,K=K,Y=Y,M=M,h=hh,days=e['days'])
        if g=='FULL' or g.endswith('B'):print(m,g,len(hh),int((K>0).sum()),np.median(K),round(time.time()-start,1),flush=True)
if __name__=='__main__':
    for m in sys.argv[1:]:run(m)
