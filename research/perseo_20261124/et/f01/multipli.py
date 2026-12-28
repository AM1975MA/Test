"""Reality Check di White e SPA di Hansen sui rendimenti mensili netti, appaiati per data."""
from metodi import *
B=4999
def weights(n,l):
    rng=np.random.default_rng(20261228+l)
    x=rng.integers(n,size=(B,n));keep=rng.random((B,n))>1/l
    for j in range(1,n):x[:,j]=np.where(keep[:,j],(x[:,j-1]+1)%n,x[:,j])
    counts=np.bincount((x+np.arange(B)[:,None]*n).ravel(),minlength=n*B).reshape(B,n)
    np.testing.assert_equal(counts.sum(1),np.full(B,n))
    return counts/n
def lrv(y,l):
    n=y.shape[1];t=np.arange(n)
    a=1.-1./l
    k=((n-t)/n)*a**t+t/n*a**(n-t)
    k=k[abs(t[:,None]-t)]
    return ((y@k)*y).sum(1)/n
def test(R,base,limits,l,W):
    x=R-R[base]
    n=x.shape[1];mu=x.mean(1);y=x-mu[:,None]
    sd=np.sqrt(np.maximum(0.,lrv(y,l)));valid=sd>1.e-12
    z=sd/np.sqrt(n);z[~valid]=np.inf
    obs=mu/z
    shift=np.where(obs< -np.sqrt(2*np.log(np.log(n))),obs,0)
    out={}
    U=W@y.T
    for name,pool in limits.items():
        ind=np.unique(np.array(pool,dtype=int));ind=ind[valid[ind]]
        if not len(ind):
            out[name]=[0,'','',np.nan,np.nan,np.nan,np.nan,np.nan];continue
        w=ind[mu[ind].argmax()];s=ind[obs[ind].argmax()]
        white=U[:,ind].max(1);spa=(U[:,ind]/z[ind]+shift[ind]).max(1)
        def p(k,ref):return (1+np.sum(k>=ref-1.e-13))/(B+1) if ref>0 else 1.
        out[name]=[len(ind),w,s,mu[w]*1.e4,mu[s]*1.e4,obs[s],p(white,mu[w]),p(spa,obs[s])]
    return out
def job(pair):
    g,m=pair;days,mo,y,pan,_,nm=archive(pair)
    ixs={k:b for k,(b,names) in pan.items()}
    b,r,t=ixs['griglia'][0],ixs['griglia'][4],ixs['griglia'][5]
    H,hn=pan['storico']
    def ident(n):return ixs['storico'][hn.index(n)]
    e=ident('W39 SOLO_E');q=ident('W40 QUALITA');zero=ident('W40B ZERO')
    assert b==ident('BP') and r==ident('RELATIVA')
    for j,label in [(b,'BP'),(r,'RELATIVA'),(e,'SOLO_E'),(q,'QUALITA'),(zero,'ZERO'),(t,'GIORNO')]:nm[j]=label
    fam={k:ixs[k] for k in ['conto','storico','griglia','portafogli']+['W'+str(j) for j in range(31,41)]}
    fam.update({'primo':ixs['primo'],'secondo':ixs['secondo'],'pesi':ixs['pesi'],'RELATIVA':[r],'SOLO_E':[e],'QUALITA':[q],'GIORNO':[t],'TUTTO1':[ixs['portafogli'][24]]})
    controls={b:fam}
    cases=[(b,'BP',fam)]
    for j,name in [(r,'RELATIVA'),(e,'SOLO_E')]:
        cases.append((j,name,{'ingressi':ixs['griglia']+ixs['W40']+[e], 'QUALITA':[q],'SOLO_E':[e],'ZERO':[zero],'GIORNO':[t]}))
    rows=[]
    for l in [6,3,12]:
        W=weights(82,l)
        for ref,lab,sets in cases:
            for k,vals in test(y,ref,sets,l,W).items():
                n,i,j,*stats=vals
                if k==lab:continue
                rows.append([m,g,l,lab,k,n,nm[i] if n else '',nm[j] if n else '',*stats])
    print(m,g,flush=True)
    return rows
def checktest():
    W=weights(82,6);rng=np.random.default_rng(786)
    z=rng.normal(0,.01,82)
    D=np.array([z,z+0.01+np.sin(np.arange(82))*.001, z-.01-np.sin(np.arange(82))*.001])
    e=test(D,0,{'su':[1],'giu':[2],'due':[1,1]},6,W)
    assert e['su'][-2:]==[.0002,.0002] and e['giu'][-2:]==[1.,1.] and e['due']==e['su']
    y=D-D.mean(1,keepdims=True)
    s=(y*y).mean(1)
    for k in range(1,82):
        s+=2*((1-k/82)*(5/6)**k+k/82*(5/6)**(82-k))*(y[:,:-k]*y[:,k:]).sum(1)/82
    np.testing.assert_allclose(s,lrv(y,6),atol=1.e-13)
if __name__=='__main__':
    checktest()
    df=pd.DataFrame(sum(parallel(job,U),[]),columns='area gruppo L base famiglia distinti migliore_RC migliore_SPA pb_RC pb_SPA statistica_SPA p_RC p_SPA'.split())
    prv('multipli',df)
    save('multipli',df.query("gruppo=='FULL'"))
    u=df.query("gruppo!='FULL'").copy()
    u['due']=(u.p_RC<=.05)&(u.p_SPA<=.05)
    save('multipli_meta',u.groupby(['area','L','base','famiglia']).agg(valutabili=('p_RC','count'),entrambi=('due','sum'),med_RC=('p_RC','median'),med_SPA=('p_SPA','median')).reset_index())
