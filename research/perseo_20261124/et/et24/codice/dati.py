"""Osservazioni sui soli strumenti. Nessun input da UNICA o dalle rose."""
from comune import *
from assi import assi,stato
from movimento import calc,circular,proietta,phasegrid
from numpy.lib.stride_tricks import sliding_window_view as sw
def profilo(x):
    # Una serie per colonna. Le righe di riempimento sono tutte dopo la fine.
    a=assi(x,False)
    v,r,b=a['N'][:3]
    o=stato(v,r,b,0)
    return np.stack((v,r,b),-1),o,a['sig']
def fasi(x):
    # Risparmia il ricalcolo dei punti condivisi da più finestre.
    n=len(x);ch=np.full((n,2),np.nan);u=np.full(n,np.nan+1j*np.nan);w=np.full(n,np.nan)
    ch[21:]=calc(sw(np.diff(np.log(x)),21),False)
    z=sw(ch[21:],63,axis=0)
    u[83:],w[83:]=proietta(z[:,0],z[:,1],21)[:2]
    return u,w
def term(u,w):
    mu,ss,per,irr,dr=circular(u,w)
    z=u[:,-1];p=z*u[:,-2].conj()
    return np.column_stack([z.real,z.imag,w[:,-1],p.real,p.imag,mu.real,mu.imag,ss,per,irr,dr])
def construit(d,names,c,op,m):
    valid=(c>0)&np.isfinite(c+op)
    cs=[];ix=[];out=[];cov=[];tests=[]
    mo,nx=calendario(d)
    for j in range(len(names)):
        s=np.flatnonzero(valid[:,j]);ix.append(s);cs.append(c[s,j])
    for start in range(0,len(cs),64):
        group=cs[start:start+64];mx=max(map(len,group))
        x=np.full((max(135,mx),len(group)),np.nan)
        for k,y in enumerate(group):x[:len(y),k]=y
        axes,oc,sigma=profilo(x)
        for k,y in enumerate(group):
            j=k+start;ii=ix[j]
            s=np.arange(104,len(y))
            s=s[(ii[s]<len(d)-1)&(ii[s]-ii[s-104]<126)]
            nvalid=len(s)
            if len(s):s=s[(oc[s,k]>0)&(oc[s-3,k]>0)&(sigma[s,k]>1.00001e-6)]
            no=len(s)
            if len(s):
                u,w=fasi(y)
                idx=s[:,None]+np.arange(-21,1,3)
                f=term(u[idx],w[idx])
                log=np.log(y);h=np.array([1,3,5,10,21,63])
                scaled=(log[s,None]-log[s[:,None]-h])/(np.sqrt(h)*sigma[s,k,None])
                dd=log[s]-sw(log,63)[s-62].max(1)
                base=np.column_stack([scaled,np.log(sigma[s,k]),dd,axes[s,k],axes[s-3,k]])
                state=oc[s,k];prev=oc[s-3,k]
                track=oc[s[:,None]+np.arange(-9,1),k]
                flips=(track[:,1:]!=track[:,:-1]).sum(1)
                run=(track[:,::-1]==state[:,None]).cumprod(1).sum(1)
                vec=np.column_stack([base,f,flips,run])
                use=np.isfinite(vec).all(1)&(track>0).all(1)
                if use.any():
                    # Préfixes indépendants et conversion directe à la grille ET21
                    if j%13==0 or len(tests)<4:
                        for z in np.unique(np.flatnonzero(use)[[0,-1]]):
                            l=s[z]+1
                            a0,o0,_=profilo(y[:l,None])
                            np.testing.assert_allclose(a0[-1,0],axes[l-1,k],atol=1e-8,rtol=1e-8)
                            assert o0[-1,0]==state[z] and o0[-4,0]==prev[z]
                            ch=calc(sw(np.diff(log[l-105:l]),21)[None],False)
                            pu,pw=phasegrid(ch)[:2];ref=term(pu,pw)
                            np.testing.assert_allclose(ref[0],f[z],atol=3e-9,rtol=1e-8)
                            tests.append([m,names[j],str(d[ii[l-1]].date()),abs(ref[0]-f[z]).max(),abs(a0[-1,0]-axes[l-1,k]).max()])
                    ss=s[use];i=ii[ss]+1
                    out.append(dict(i=i,j=np.full(len(i),j),x=vec[use],prev=prev[use],state=state[use],
                        clean=(ii[ss]-ii[ss-104]==104),past=y[ss]/y[ss-3]-1))
                nuse=int(use.sum())
            else:nuse=0
            cov.append([m,names[j],len(ii),nvalid,no,nuse])
        if start%256==0:print(m,start,len(out),flush=True)
    full={key:np.concatenate([z[key] for z in out]) for key in out[0]}
    i=full['i'];j=full['j']
    assert np.all(valid[i-1,j])
    full['mo']=mo[i]
    for h in HOR+['M']:
        e=nx[i] if h=='M' else i+h
        good=(e>i)&(e<len(d))
        full['r'+str(h)]=np.where(good,op[np.clip(e,0,len(d)-1),j]/op[i,j]-1,np.nan)
    np.savez(OUT/f'{m}_pannello.npz',**full)
    print(m,len(i),(mo[i]>=0).sum(),len(tests))
    return cov,tests
if __name__=='__main__':
    cov=[];ts=[]
    for m in MK:
        co,t=construit(*dati(m),m);cov.extend(co);ts.extend(t)
        salva(pd.DataFrame(cov,columns=['market','ticker','barre','storia105','assi','misure']),'copertura.csv')
        salva(pd.DataFrame(ts,columns=['market','ticker','cut','err_fase','err_assi']),'prefissi.csv')
