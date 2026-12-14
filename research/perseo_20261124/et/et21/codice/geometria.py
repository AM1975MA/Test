import os
for k in ['OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS','NUMEXPR_NUM_THREADS']:os.environ[k]='1'
import numpy as np,pandas as pd
from pathlib import Path
from itertools import product
from functools import lru_cache
from numpy.lib.stride_tricks import sliding_window_view
D=Path('dati');O=Path('risultati');O.mkdir(exist_ok=True)
M=['USA','EU','TR'];HS=['5','10','21','M'];K=['market','date','ticker']
MAIN=['livello','grezza','costante','netta']
def save(t,name):
    t.to_csv(O/name,index=False,compression=dict(method='gzip',mtime=0) if name.endswith('.gz') else None)
def dati(m):
    with np.load(D/(m+'.npz')) as z:
        return pd.DatetimeIndex(z['dates']),pd.Index(z['names']),z['close'],z['open'],z['volume']
def gruppi(ok):
    code=np.packbits(ok,axis=1)
    if code.shape[1]<=8:
        c=np.zeros((len(code),8),'uint8');c[:,:code.shape[1]]=code;key=c.view('uint64').ravel()
    else:key=np.ascontiguousarray(code).view('V'+str(code.shape[1])).ravel()
    order=np.argsort(key,kind='stable')
    for ix in np.split(order,np.flatnonzero(key[order][1:]!=key[order][:-1])+1):
        if len(ix):yield ix,ok[ix[0]]
def qrpos(x):
    q,r=np.linalg.qr(x);d=np.sign(np.diag(r));return q*d,r*d[:,None]
@lru_cache(maxsize=16384)
def polinomio(mask,degree):
    good=np.frombuffer(mask,dtype='?');u=np.linspace(-1,0,21)[good]
    B=np.vander(u,degree+1,increasing=True)
    q,r=qrpos(B)
    L=np.linalg.solve(r,q.T)
    h=q[-1]@q[-1]
    return q,L,h
def moto(W,degree=2):
    # Le colonne sono i rendimenti in ordine crescente.
    shap=W.shape[:-1]; w=W.reshape(-1,21)
    out=np.full((len(w),6),np.nan)
    for ids,b in gruppi(np.isfinite(w)):
        if not b[-1] or b.sum()<17:continue
        Q,L,h=polinomio(b.tobytes(),degree)
        x=w[ids][:,b]; beta=x@L.T; v=beta[:,0];error=(x[:,-1]-v)/np.sqrt(1-h)
        out[ids,0]=v;out[ids,1]=error*abs(error)
        if degree>=1:out[ids,2]=beta[:,1]/20
        if degree>=2:out[ids,3]=2*beta[:,2]/400
        modes=x@Q
        out[ids,4]=np.sum(modes[:,1:]**2,axis=1)/np.maximum(np.sum((x-x.mean(1,keepdims=True))**2,axis=1),1e-20)
        out[ids,5]=error
    return out.reshape(*shap,6)
def quadratura(t,P,origin=0.):
    # Proiezione fuori da {1,t}. Fattore polare via SVD sottile.
    x=np.array(t,dtype=float);phi=2*np.pi*x/P+origin
    G=np.column_stack([np.cos(phi),-np.sin(phi)])
    q,_=qrpos(np.column_stack([np.ones(len(t)),(x-x.mean())/len(t)]))
    H=G-q@(q.T@G)
    left,s,rt=np.linalg.svd(H,full_matrices=False)
    if min(s)<1e-9 or s[0]/s[1]>10:raise ArithmeticError('Base mal condizionata')
    U=left@rt
    C=(rt.T*(1/s))@rt
    F=C@U.T
    return G,H,q,U,F,(s**-2).sum()
def proietta(v,r,P,control=False):
    # Una sola rotazione di riferimento per i due canali. Supporto comune.
    shape=v.shape[:-1];a=v.reshape(-1,63);b=r.reshape(-1,63)
    zv=np.full(len(a),np.nan+1j*np.nan);zr=zv.copy(); w=np.full(len(a),np.nan)
    for ix,mask in gruppi(np.isfinite(a)&np.isfinite(b)):
        n=mask.sum()
        if n<48 or not mask[-1]:continue
        G,H,q,U,F,tr=quadratura(np.arange(-62,1)[mask],P)
        if control:
            q2,T=qrpos(H);F=np.linalg.solve(T,q2.T)
        def coeff(x):
            x=x[ix][:,mask];d=x@F.T
            z=d[:,0]+1j*d[:,1];err=x-(x@q)@q.T-d@H.T
            noise=tr*(err*err).sum(1)/(n-4)
            # soglia relativa per i segnali a energia armonica numericamente nulla
            valid=(abs(z)>1e-10*np.maximum(np.sqrt((x*x).mean(1)),1.e-23))
            z=np.where(valid,z,np.nan+1j*np.nan)
            return z,abs(z)/np.sqrt(abs(z)**2+noise)
        zv[ix],g=coeff(a);zr[ix],l=coeff(b);w[ix]=g*l
    def unit(z):return z/np.maximum(abs(z),1e-100)
    with np.errstate(invalid='ignore'):
        unitcross=unit(zr)*unit(zv).conj()
    return tuple(x.reshape(shape) for x in (unitcross,w,zv,zr))
def simulate(W,degree=2):
    assert W.shape[1]==86
    # 63 + 3 letture degli assi. 20 rendimenti precedenti ai 66.
    motion=moto(sliding_window_view(W,21,axis=-1),degree)
    past=W[:,-24:-3]
    drift=np.nansum(past,1)/np.maximum(np.isfinite(past).sum(1),1)
    signs=np.array(list(product([-1,1],repeat=3)))
    tails=drift[:,None,None]+abs(W[:,-3:]-drift[:,None])[:,None,:]*signs[None,:,:]
    paths=np.concatenate([W[:,None,-3:],np.broadcast_to(drift[:,None,None],(len(W),1,3)),tails],1)
    history=np.broadcast_to(W[:,None,-23:-3],(len(W),10,20))
    final=moto(sliding_window_view(np.concatenate([history,paths],2),21,axis=-1),degree)
    np.testing.assert_allclose(final[:,0],motion[:,-3:],atol=1.e-11,rtol=1.e-9,equal_nan=True)
    def extend(k):
        return np.concatenate([np.broadcast_to(motion[:,None,3:63,k],(len(W),10,60)),final[...,k]],axis=-1)
    return motion,extend(0),extend(1)
def fase(sim,P,amp=False,control=False):
    motion,v,r=sim
    def f(x):return abs(x) if amp else x
    old,w0,_,_=proietta(motion[:,:63,0],f(motion[:,:63,1]),P,control)
    now,w,zv,zr=proietta(v,f(r),P,control)
    unit=now[:,0];raw=now*w;c=raw[:,0];prev=old*w0
    base=raw[:,2:].mean(1); net=c-base
    # La media di fasori unitari può avere modulo piccolo. Non la rinormalizziamo.
    d=unit-now[:,2:].mean(1)
    tang=(d*old.conj()).imag
    z=dict(livello=c.real,grezza=(c-prev).real,costante=(c-raw[:,1]).real,netta=net.real,
           seno=c.imag,angolo=np.angle(unit),peso=w[:,0],peso0=w0,ampV=abs(zv[:,0]),ampR=abs(zr[:,0]),
           prev=prev.real,inerzia=(base-prev).real,moto_fisso=(raw[:,1]-prev).real,
           pura=d.real,tangente=-old.imag*tang,delta_ang=np.angle(unit*old.conj()),
           angnet=np.angle(unit*now[:,2:].mean(1).conj()),media_null=abs(now[:,2:].mean(1)),
           delta_pura=(unit-old).real,modulo=w[:,0]-w[:,2:].mean(1),net_im=net.imag)
    test=np.isfinite(z['netta'])&np.isfinite(z['prev'])
    np.testing.assert_allclose(z['netta'][test],(z['grezza']-z['inerzia'])[test],atol=1e-13)
    return z
def calcola(W,extra=True):
    s=simulate(W)
    out=fase(s,21);mot=s[0][:,-1]
    for k,i in zip(['V','R','A','J','share','errore'],range(6)):out[k]=mot[:,i]
    out['n21']=np.isfinite(W[:,-21:]).sum(1)
    out['trend']=np.nansum(W[:,-21:],1)/np.maximum(out['n21'],1)
    out['ok']=(out['n21']>=17)&np.all(np.isfinite(W[:,-3:]),axis=1)&(abs(out['trend'])>1e-12)&np.isfinite(out['netta'])&np.isfinite(out['prev'])&np.isfinite(out['costante'])
    if extra:
        for p in (10,42):
            alt=fase(s,p);out['P'+str(p)]=alt['netta'];out['liv'+str(p)]=alt['livello']
        alt=fase(s,21,True);out['ampiezza']=alt['netta'];out['livU']=alt['livello']
        for d in [0,1]:
            alt=fase(simulate(W,d),21);out['grado'+str(d)]=alt['netta']
        # Soglia robusta e fissa per ciascuna finestra, prima dei tre rendimenti finali.
        q=W[:,:-3];med=np.nanmedian(q,axis=1,keepdims=True)
        lim=3*1.4826*np.nanmedian(abs(q-med),axis=1,keepdims=True)
        clipped=np.clip(W,-lim,lim)
        out['limite']=fase(simulate(clipped),21)['netta']
        chk=fase(s,21,control=True)
        np.testing.assert_allclose(chk['netta'],out['netta'],atol=2e-11,rtol=0,equal_nan=True)
        out['qr_err']=abs(chk['netta']-out['netta'])
    return pd.DataFrame(out)
def returns(cl):
    l=np.log(np.where(cl>0,cl,np.nan));return np.diff(l,axis=0,prepend=np.nan)
def take(y,i,j):
    assert min(i)>=86 and min(j)>=0
    return y[i[:,None]+np.arange(-86,0),j[:,None]]
def rose():
    y=pd.read_csv(D/'esiti.csv.gz',dtype={'h':str},parse_dates=['date','end'],float_precision='round_trip')
    return y[(y.date>='2022-01-01')&(y.date<'2026-11-01')].copy()
def main():
    d=rose();out=[]
    for m in M:
        days,names,cl,op,vol=dati(m)
        g=d[d.market==m].copy();ix=days.get_indexer(g.date);ff=days.get_indexer(g.end);j=names.get_indexer(g.ticker)
        ok=(ff>ix)&(op[ix,j]>0)&(op[ff,j]>0)&(vol[ix,j]>0)&(vol[ff,j]>0)
        np.testing.assert_array_equal(ok,g.ret.notna())
        np.testing.assert_allclose(op[ff[ok],j[ok]]/op[ix[ok],j[ok]]-1,g.ret[ok],atol=1e-14)
        g['horizon']=ff-ix
        r=g[g.h=='5'][K].reset_index(drop=True)
        W=take(returns(cl),days.get_indexer(r.date),names.get_indexer(r.ticker))
        f=calcola(W)
        tab=pd.concat([r,f],axis=1);out.append(g.merge(tab,on=K,validate='m:1'))
        print(m,len(f),f.ok.sum(),f.qr_err.max(),flush=True)
    t=pd.concat(out,ignore_index=True);t['mo']=t.date.dt.strftime('%Y-%m')
    save(t,'segnali.csv.gz')
if __name__=='__main__':main()
