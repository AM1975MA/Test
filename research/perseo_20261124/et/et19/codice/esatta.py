from geometria import *
from walsh import estendi
import walsh,ctypes
from numpy.ctypeslib import ndpointer
lib=ctypes.CDLL(str(Path('cubo.so').resolve()))
lib.project.argtypes=[ndpointer(np.float64,flags='C_CONTIGUOUS'),ctypes.c_int,ctypes.c_int,ndpointer(np.float64,flags='C_CONTIGUOUS')]
lib.project.restype=None
def proj(x):
    x=np.ascontiguousarray(x,dtype=np.float64)
    assert x.ndim==2 and 1<=x.shape[1]<=21
    ans=np.empty(len(x));lib.project(x,x.shape[1],len(x),ans)
    return ans
def exact(W,seed=None):
    shape=W.shape[:-1];w=W.reshape(-1,21);res=np.full(len(w),np.nan)
    for ids,b in gruppi(np.isfinite(w)):
        if not b[-1] or b.sum()<17:continue
        Q,L,h=polinomio(b.tobytes(),2)
        r=-L[0].copy();r[-1]+=1;r/=np.sqrt(1-h)
        # le righe identiche condividono la proiezione
        ww=w[ids][:,b]*r
        a,back=np.unique(ww,axis=0,return_inverse=True)
        e=a.sum(1)
        res[ids]=(e*abs(e)-proj(a))[back]
    return res.reshape(shape)
def prove():
    rng=np.random.default_rng(411)
    z=[]
    for n in [7,10,14,17,19,21]:
        a=rng.normal(size=n)/np.sqrt(n)
        total=0.;rs=[]
        for k in range(0,2**n,32768):
            s=1.-2*((np.arange(k,min(k+32768,2**n))[:,None]>>np.arange(n))&1)
            y=s@a
            total+=(y*abs(y))@s
            if n<=10:rs.append(s)
        correct=total.sum()/2**n;fast=proj(a[None,:])[0]
        if rs:
            b=np.concatenate(rs);x=b*a;e=x.sum(1);rem=e*abs(e)-proj(x)
            err=np.max(abs(b.T@rem/len(b)))
            assert err<1e-10
        else:err=np.nan
        assert abs(fast-correct)<1e-10
        z.append(dict(n=n,patterns=2**n,direct=correct,fast=fast,diff=abs(fast-correct),orth=err))
    save(pd.DataFrame(z),'prova_cubo.csv')
def analisi():
    walsh.orto=exact
    d=rose().query("h=='5'");out=[]
    for m in M:
        days,names,cl,op,vol=dati(m)
        g=d[d.market==m].copy().reset_index(drop=True);ix=days.get_indexer(g.date);j=names.get_indexer(g.ticker)
        W=take(returns(cl),ix,j);sim=simulate(W)
        z=estendi(W,sim,None);f=fase(z,21)
        for p in (10,42):f['P'+str(p)]=fase(z,p)['netta']
        f['R']=z[0][:,-1,1]
        f['oldR']=sim[0][:,-1,1]
        out.append(pd.concat([g[K],pd.DataFrame(f).add_prefix('D_')],axis=1))
        print(m,flush=True)
    save(pd.concat(out),'esatta.csv.gz')
def noise():
    z=[]
    for kind,seed in [('iid',120),('t5',121),('impulso',122)]:
        rng=np.random.default_rng(seed)
        W=rng.normal(size=(12000,86)) if kind!='t5' else rng.standard_t(5,(12000,86))*np.sqrt(.6)
        if kind=='impulso':W[:,-1]*=7
        buf=sliding_window_view(W[:,3:],21,axis=-1);m=moto(buf)
        r=exact(buf)
        for p in (10,21,42):
            u,g,x,y=proietta(m[:,:,0],r,p)
            c=(y*x.conj()).mean()/np.sqrt((abs(x)**2).mean()*(abs(y)**2).mean())
            z.append(dict(null=kind,axis='Esatta',P=p,n=len(W),re=c.real,im=c.imag,mod=abs(c),cos=u.real.mean(),sin=u.imag.mean(),w=g.mean(),residual_energy=(r*r).mean()/(m[:,:,1]**2).mean(),fraction_changed=np.mean(r*m[:,:,1]<0)))
        print(kind,flush=True)
        save(pd.DataFrame(z),'controllo_esatta.csv')
if __name__=='__main__':prove();analisi();noise()
