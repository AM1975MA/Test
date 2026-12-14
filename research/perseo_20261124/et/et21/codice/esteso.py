from movimento import *
from valuta import draws
from base import *
def adaptive(W):
    assert W.shape[1]==110
    ch=calc(sliding_window_view(W,21,axis=-1),False)
    sigs=[signal(W,ch,k) for k in (0,3,6,9)]
    s=sigs[0]
    A=sliding_window_view(ch,63,axis=1)[:,::3]
    u,w,v,r=proietta(A[:,:,0],A[:,:,1],21)
    a=np.stack([g.D for g in sigs],axis=1)
    b=np.stack([g.weight for g in sigs],axis=1)
    weights=np.array([3,2,1])
    seq=[circular(u[:,i:i+8],w[:,i:i+8]) for i in [2,1,0]]
    st=np.stack([c[1] for c in seq],axis=1)
    def filt(j,wt):
        g=b[:,j:j+3]*wt
        return (a[:,j:j+3]*g).sum(1)/np.maximum(g.sum(1),1.e-15)
    out=pd.DataFrame(dict(D0=a[:,0],direction=np.sign(s.trend),Dprev=a[:,1],fixed=filt(0,weights),fixedprev=filt(1,weights),adaptive=filt(0,weights*st),
        stability=st[:,0],strength=seq[0][2],quality=w[:,-1],last=s.angle,mu=np.angle(seq[0][0])))
    return out,u[:,-1],ch
def extract():
    d=rose().query('position>0').copy();d['mo']=d.date.dt.strftime('%Y-%m')
    for m in M:
        info='esteso_'+m
        raw=pd.read_csv(D/(info+'.csv.gz'),float_precision='round_trip');raw['mo']=raw.date.str[:7]
        z=raw.merge(d[['market','mo','ticker']].assign(known=1),how='left',on=['market','mo','ticker'],validate='m:1')
        z=z[(z.i>=111)&z.known.isna()].copy()
        with np.load(D/(info+'.npz')) as file:
            c=file['close'];L=np.log(np.where(c>0,c,np.nan))
        i=z.i.to_numpy();j=z.j.to_numpy()
        W=np.diff(L[i[:,None]+np.arange(-111,0),j[:,None]],axis=1)
        # Esclusione basata soltanto sul prefisso
        ok=np.isfinite(W).all(axis=1)&(i>=111)
        z=z.loc[ok].reset_index(drop=True);W=W[ok];i=i[ok];j=j[ok]
        assert i.min()>=111 and i.max()+2<len(c)
        r=[]
        for k in range(0,len(z),1800):
            ix=slice(k,k+1800);X=W[ix]
            t,u,ch=adaptive(X)
            f=np.diff(L[i[ix,None]+np.arange(-1,3),j[ix,None]],axis=1)
            ext=np.column_stack([X[:,-20:],f])
            p=calc(sliding_window_view(ext,21,axis=-1),False)
            a=np.concatenate([ch[:,-60:],p],axis=1)
            nu=proietta(a[...,0],a[...,1],21)[0]
            t['actual']=np.angle(nu*u.conj())
            r.append(t)
            print(m,k+len(t),len(z),flush=True)
        a=pd.concat([z,pd.concat(r,ignore_index=True)],axis=1)
        np.testing.assert_allclose(a.D0,a.D,atol=2.e-10,rtol=0,equal_nan=True)
        save(a.drop(columns=['known']),'pannello_'+m+'.csv.gz')
if __name__=='__main__':extract()
