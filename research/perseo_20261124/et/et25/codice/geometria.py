"""Percorso nello spazio normalizzato di ET18, sulla maschera immutata di ET24."""
from comune import *
from assi import assi,stato
DEST=Path(sys.argv[3])
def norm(p):
    return np.linalg.norm(p,axis=1)
def unit(p):
    s=norm(p)
    return p/np.where(s>1.e-10,s,np.inf)[:,None]
def geo(x,y,z):
    p=y-z;q=x-y
    v=unit(p);u=unit(q)
    accel=(q-p)/9
    tang=(v*accel).sum(1)
    normal=norm(accel-v*tang[:,None])
    cross=np.cross(v,u)
    dot=(u*v).sum(1)
    turn=np.arctan2(norm(cross),dot)
    chord=norm(p+q)
    curv=2*norm(cross)/np.where(chord>1.e-10,chord,np.inf)
    return np.column_stack((abs(x),abs(x).min(1),norm(q)/3,(abs(x)-abs(y))/3,
           np.where(x*y<0,q/3,0.),norm(accel),tang,normal,turn,cross,np.log1p(curv)))
def make(m):
    a=carica(m);d,names,cl,op=dati(m)
    valid=(cl>0)&np.isfinite(cl+op)
    group=np.searchsorted(a['j'],np.arange(len(names)+1))
    out=np.full((len(a['i']),22),np.nan)
    test=[];mxerr=0
    for b in range(0,len(names),64):
        series=[np.flatnonzero(v) for v in valid[:,b:b+64].T]
        panel=np.full((max(135,max(map(len,series))),len(series)),np.nan)
        for k,r in enumerate(series):panel[:len(r),k]=cl[r,b+k]
        axes=np.stack(assi(panel,False)['N'][:3],-1)
        for k,r in enumerate(series):
            j=b+k
            l,h=group[j:j+2]
            if l==h:continue
            s=np.searchsorted(r,a['i'][l:h]-1)
            assert np.all(r[s]==a['i'][l:h]-1) and np.all(s>=104)
            x,y,z=[axes[s-t,k] for t in (0,3,6)]
            err=abs(np.column_stack([x,y])-a['x'][l:h,8:14]).max()
            mxerr=max(err,mxerr)
            assert err<1.e-8
            np.testing.assert_array_equal(stato(*x.T,0),a['state'][l:h])
            np.testing.assert_array_equal(stato(*y.T,0),a['prev'][l:h])
            out[l:h]=np.column_stack([z,geo(x,y,z)])
            if j%13==0 or len(test)<4:
                for t in np.unique([0,len(s)-1]):
                    pref=panel[:s[t]+1,k,None].copy()
                    ax=np.stack(assi(pref,False)['N'][:3],-1)
                    x0,y0,z0=ax[[-1,-4,-7],0]
                    check=np.r_[z0,geo(x0[None],y0[None],z0[None])[0]]
                    np.testing.assert_allclose(check,out[l+t],atol=2.e-8,rtol=1.e-8)
                    test.append([m,names[j],str(d[r[s[t]]].date()),err,abs(check-out[l+t]).max()])
    assert np.isfinite(out).all()
    np.save(DEST/f'{m}_geo.npy',out)
    print(m,out.shape,mxerr,len(test),flush=True)
    return test
if __name__=='__main__':
    tests=[]
    for m in MK:tests.extend(make(m))
    salva(pd.DataFrame(tests,columns=['market','ticker','cut','errore24','errore_prefisso']),'prefissi.csv')
