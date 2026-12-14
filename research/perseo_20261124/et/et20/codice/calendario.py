from fase import *
from piani import leggi as reload_t
def second(m,a):
    dt,nm,r,b,rs,o=a
    mo=dt.to_period('M');starts=np.flatnonzero(~mo.duplicated())+10
    ok=np.isfinite(b)&np.isfinite(rs)&np.isfinite(r)
    cm=np.vstack([np.zeros((1,len(nm)),int),np.cumsum(ok,axis=0)])
    out=[]
    for i,k in zip(starts[:-1],starts[1:]):
        if i<86 or k>=len(dt):continue
        j=np.where(cm[i]-cm[i-86]==86)[0]
        if not len(j):continue
        out.append(pd.DataFrame(dict(market=m,date=dt[i].strftime('%Y-%m-%d'),ticker=nm[j],i=i,j=j,k=k,end=dt[k].strftime('%Y-%m-%d'),src='Mezzo')))
    return target(a,pd.concat(out,ignore_index=True))
def parts(p,q):
    h=extend(p,q)
    va=harmonic(p[...,0]);ra=harmonic(p[...,1]);a=ra*va.conj()
    v=harmonic(h[...,0]);r=harmonic(h[...,1]);u=r*v.conj()
    vr=v*va[:,None,:].conj();rr=r*ra[:,None,:].conj()
    def diff(z):return (z[:,0]-z[:,1:].mean(1)).real[:,1]
    vc=diff(vr);rc=diff(rr);inter=diff((vr-1).conj()*(rr-1))
    np.testing.assert_allclose(vc+rc+inter,invariant(a,u).real[:,1],atol=2.e-12,rtol=0.)
    return pd.DataFrame(dict(V21=vc,R21=rc,X21=inter))
def risk(g,a):
    dt,nm,r,b,rs,o=a
    n=len(g);out=np.full((n,3),np.nan)
    for (i,k),t in g.groupby(['i','k']):
        x=o[i:k+1,t.j.to_numpy()]
        assert len(x)==k-i+1 and k>i
        ret=np.diff(np.log(x),axis=0);vol=ret.std(0)
        low=x.min(0)/x[0]-1
        out[t.index]=np.column_stack([vol,low,ret.sum(0)])
    return pd.DataFrame(out,columns=['nextvol','minimum','logret'])
def main():
    for m in M:
        a=carica(m);g0=reload_t(m)
        for tag,g in [('Mezzo',second(m,a)),('Inizio',g0[g0.src=='Archivio'].reset_index(drop=True))]:
            pieces=[]
            for k in range(0,len(g),2000):
                t=g.iloc[k:k+2000]; W=window(a[2],t)
                if tag=='Inizio':
                    idx=t.key.to_numpy()
                    pathslist=[]
                    for seq in np.unique(idx//2000):
                        idx0=idx[idx//2000==seq]%2000
                        with np.load('cache/'+m+str(seq*2000)+'.npz') as c:pathslist.append((c['first'][idx0],c['last'][idx0],idx[idx//2000==seq]))
                    order=np.argsort(np.concatenate([w[2] for w in pathslist]))
                    p,q=[np.concatenate([w[h] for w in pathslist])[order][np.argsort(np.argsort(idx))] for h in [0,1]]
                    if k==0:
                        pp,qq=paths(W[:8]);np.testing.assert_allclose(pp,p[:8]);np.testing.assert_allclose(qq,q[:8])
                    v=parts(p,q)
                    err=abs(v.sum(1).to_numpy()-t.B_21.to_numpy())
                    assert np.nanmax(err)<1.e-10
                else:
                    p,q=paths(W)
                    v=pd.concat([parts(p,q),singolo(p,q),mult(p,q,'B',1)],axis=1)
                pieces.append(v)
            cols=K+['i','j','k','mo','trend','recent','intensity','n21','length','retM','ret21','vol21']
            if tag=='Inizio':cols+=['D','I','soloR','soloV','B','B_21','B_T','B_std','ampR','ampV']
            z=pd.concat([g[cols],pd.concat(pieces,ignore_index=True),risk(g,a)],axis=1)
            assert np.nanmax(abs(np.expm1(z.logret)-z.retM))<1.e-11
            save(z,'scambio_'+tag+'_'+m+'.csv.gz');print(m,tag,len(z),flush=True)
if __name__=='__main__':main()
