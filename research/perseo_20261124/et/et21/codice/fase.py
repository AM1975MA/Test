from prepara import *
from geometria import proietta,qrpos
PP=(10.5,21.,42.)
def extend(p,q):
    # 63 dati fino a s−3 e 3 nuove letture per i nove percorsi
    return np.concatenate([np.broadcast_to(p[:,None,3:],(len(p),9,60,2)),q],axis=2)
def unit(z):
    with np.errstate(divide='ignore',invalid='ignore'):
        return z/np.where(abs(z)>1.e-100,abs(z),np.nan)
def invariant(prev,cur):
    return (cur[:,0]-cur[:,1:].mean(1))*prev.conj()
def singolo(p,q):
    now=extend(p,q)
    a,qa,va,ra=proietta(p[...,0],p[...,1],21)
    u,qu,v,r=proietta(now[...,0],now[...,1],21)
    d=u[:,0]-u[:,1:].mean(1);t=invariant(a,u)
    v_only=invariant(unit(va),unit(v));r_only=invariant(unit(ra),unit(r))
    def diff(x):return x[:,0]-x[:,1:].mean(1)
    h=2.**(np.arange(-20,1)/7)
    resp=unit((h/h.sum())@np.exp(2j*np.pi*np.arange(-20,1)/21))
    z=np.exp(1j*1.231)
    err=abs(invariant(a*z,u*z)-t)
    if np.isfinite(err).any():assert np.nanmax(err)<1.e-12
    return pd.DataFrame(dict(D=d.real,Im=d.imag,I=t.real,T=t.imag,Dc=(d*resp).real,old=a.real,oldY=a.imag,level=u[:,0].real,
        ampV=diff(np.log(abs(v))),ampR=diff(np.log(abs(r))),soloV=v_only.real,soloR=r_only.real,
        oldweight=qa,weight=qu[:,0],amplitude=diff(qu),err=err,
        angle=np.angle(u[:,0]*a.conj()),shift=abs(d),raw=(u[:,0]*a.conj()).real))
@lru_cache(None)
def kernel(drop=-1):
    use=np.ones(63,bool)
    if drop>=0:use[drop*7:(drop+1)*7]=False
    t=np.arange(-62,1)[use]
    q,_=qrpos(np.stack([np.ones(len(t)),t/63],1))
    u=2*np.pi*t[:,None]/np.array(PP)
    G=np.stack([np.cos(u),-np.sin(u)],axis=-1).reshape(len(t),-1)
    H=G-q@(q.T@G)
    left,s,rt=np.linalg.svd(H,full_matrices=False)
    A=(rt.T*(1/s))@rt
    U=left@rt;F=A@U.T
    assert np.linalg.cond(H)<10 and np.max(abs(F@G-np.eye(6)))<1.e-12
    assert np.max(abs(U.T@U-np.eye(6)))<1.e-12
    assert np.max(abs(np.linalg.lstsq(H,np.eye(len(t)),rcond=None)[0]-F))<1.e-12
    return use,F[::2]+1j*F[1::2],np.column_stack([q,U]),np.sum(F*F,axis=1).reshape(3,2).sum(1)/(len(t)-8)
def harmonic(x,drop=-1,qual=False):
    use,F,A,tr=kernel(drop)
    x=x[...,use] if drop>=0 else x
    z=x@F.real.T+1j*(x@F.imag.T)
    e=(x*x).sum(-1,keepdims=True)
    z=np.where(abs(z)>1.e-11*np.maximum(np.sqrt(e),1.e-35),z,np.nan)
    if not qual:return unit(z)
    v=np.maximum(e-((x@A)**2).sum(-1,keepdims=True),0.)
    return unit(z),abs(z)/np.sqrt(abs(z)**2+v*tr)
def mult(p,q,tag,orient,checks=False):
    h=extend(p,q)
    va,wv=harmonic(p[...,0],qual=True);ra,wr=harmonic(p[...,1],qual=True)
    a=ra*va.conj()
    parts=np.stack([harmonic(p[...,1],i)*harmonic(p[...,0],i).conj() for i in range(9)])
    stability=abs(parts.mean(0))
    weight=wv*wr*stability
    u=harmonic(h[...,1])*harmonic(h[...,0]).conj()
    d=u[:,0]-u[:,1:].mean(1)
    t=d*a.conj()
    def agg(y):
        return np.sum(weight*y,1)/np.maximum(weight.sum(1),1.e-15)
    if checks:
        z=np.exp(1j*np.array([1.13,-2.31,.11]))
        np.testing.assert_allclose(invariant(a*z,u*z),t,rtol=0,atol=2e-12)
    out={tag:agg(t.real),tag+'_T':agg(t.imag),tag+'_direct':agg(d.real)*orient,tag+'_std':stability.mean(1),
         tag+'_w':weight.mean(1),tag+'_eq':t.real.mean(1),tag+'_cons':abs(np.sign(t.real).sum(1))==3}
    for l,name in enumerate(['10','21','42']):
        out[tag+'_'+name]=t[:,l].real
        out[tag+'_jack'+name]=stability[:,l]
    return pd.DataFrame(out)
def clipped(p,q):
    med=np.median(p,axis=1,keepdims=True)
    u=np.median(abs(p-med),axis=1,keepdims=True)*1.4826*3
    return np.clip(p,med-u,med+u),np.clip(q,(med-u)[:,None],(med+u)[:,None])
def rs_paths(x,y):
    px=x[:,-66:-3];py=y[:,-66:-3]
    body=np.concatenate([x[:,None,-3:],abs(x[:,None,-3:])*signs],1)
    return np.stack([px,py],-1),np.stack([body,np.broadcast_to(y[:,None,-3:],body.shape)],-1)
def scores(p,q,g,a):
    with np.errstate(invalid='ignore',divide='ignore'):
        u=singolo(p,q)
        ix=np.flatnonzero(g.same86)
        pp,qq=p[ix],q[ix]
        sp,sq=rs_paths(window(a[3],g.iloc[ix]),window(a[4],g.iloc[ix]))
        x=mult(pp,qq,'B',1,True)
        y=mult(sp,sq,'S',np.sign(g.trend.to_numpy()[ix]))
        pc,qc=clipped(pp,qq);sc,sd=clipped(sp,sq)
        z=pd.concat([x,y],axis=1)
        z['Bc']=mult(pc,qc,'B',1)['B']
        z['Sc']=mult(sc,sd,'S',1)['S']
        z.index=ix
        return u.join(z)
def leggi(m):
    return pd.read_csv(O/('griglia_'+m+'.csv.gz'),float_precision='round_trip')
def main():
    report=[]
    for m in M:
        a=carica(m);g=leggi(m)
        u=g.drop_duplicates('key').reset_index(drop=True)
        pieces=[]
        for k in range(0,len(u),2000):
            with np.load('cache/'+m+str(k)+'.npz') as c:
                p,q=c['first'],c['last']
            v=scores(p,q,u.iloc[k:k+2000],a)
            pieces.append(v)
        z=pd.concat(pieces,ignore_index=True);g=g.join(z,on='key')
        invalid=(g.n21<17)|(abs(g.trend)<1e-12)|~np.isfinite(g.recent)
        g.loc[invalid,z.columns.drop(['B_cons','S_cons'])]=np.nan
        old=pd.read_csv(D/'esponenziale.csv.gz',float_precision='round_trip')[K+['exp7_D_pura']]
        t=g[g.src=='T00'].merge(old,on=K,validate='1:1')
        print(m,len(g),len(t),np.nanmax(abs(t.D-t.exp7_D_pura)),flush=True)
        t=t[np.isfinite(t.exp7_D_pura)&(t.n21>=17)&(abs(t.trend)>=1.e-12)&np.isfinite(t.recent)]
        np.testing.assert_allclose(t.D,t.exp7_D_pura,atol=1.e-10,rtol=0,equal_nan=True)
        report.append(dict(market=m,n=len(t),maxdiff=np.max(abs(t.D-t.exp7_D_pura)),maxrot=g.err.max()))
        save(g,'misure_'+m+'.csv.gz')
    save(pd.DataFrame(report),'replica.csv')
if __name__=='__main__':main()
