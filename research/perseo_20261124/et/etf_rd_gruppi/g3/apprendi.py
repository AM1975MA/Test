"""Esiti appaiati per data. Separazione temporale sull'orizzonte maggiore."""
from core import *
def market(e):
    op=e['op'];obs=e['ok'];d=e['div'];n=len(op)
    with np.errstate(all='ignore'):
        e['r']=np.zeros_like(op)
        e['r'][1:]=np.where(obs[1:]&obs[:-1],np.log((op[1:]+d[1:])/op[:-1]),np.nan)
        e['overnight']=np.where(obs,np.log((op+d)/e['pc']),np.nan)
    e['r'][~np.isfinite(e['r'])]=np.nan
    e['sum']=np.nancumsum(e['r'],axis=0)
    e['cnt']=np.cumsum(np.isfinite(e['r']),axis=0)
def features(e,g,ids,w,q,h):
    # La media nelle famiglie precede la media sul mercato.
    m=e['m'];bm=int(e['bm']);op=e['op'];fam=e['family']
    valid=(np.ones(len(fam),bool) if g=='FULL' else e['meta'][g].to_numpy(bool))&(fam!=fam[bm])
    sel=ids[h].clip(max=op.shape[1]-1)
    weight=w[h]/w[h].sum(1,keepdims=True)
    assert (ids[h][weight>0]<op.shape[1]).all()
    def agg(v):return (np.nan_to_num(v)*weight).sum(1)
    def series(v):
        x=v[h[:,None,None]+np.arange(-63,0)[None,:,None],sel[:,None,:]]
        return (np.nan_to_num(x)*weight[:,None,:]).sum(2)
    def strength(a,b):
        x=e['sum'][a]-e['sum'][a-b]
        ix=valid&(e['cnt'][a]-e['cnt'][a-b]==b)
        count=np.bincount(fam[ix])
        val=np.bincount(fam[ix],weights=x[ix])[count>0]/count[count>0]
        if len(val)==0:return (.5,0.)
        return ((val>0).mean(),val.std())
    bread,width=np.array([strength(k-1,21) for k in h]).T
    f5=np.array([strength(k-1,5)[0] for k in h])
    r=series(e['r']);gap=series(e['overnight'])
    # scomposizione da apertura ad apertura. Il residuo appartiene alla seduta precedente.
    bh=e['r'][h[:,None]+np.arange(-63,0),bm];bh=np.nan_to_num(bh)
    p5,p21,p63=[r[:,-k:].sum(1) for k in (5,21,63)]
    i5,i21,i63=[bh[:,-k:].sum(1) for k in (5,21,63)]
    vol=r.std(1);recent=r[:,-21:].std(1)
    downside=np.sqrt((r[:,-21:].clip(max=0)**2).mean(1))
    by=bh[:,-21:].std(1)
    gap21=gap[:,-21:].sum(1)
    fall=np.cumsum(r[:,::-1],axis=1).min(1).clip(max=0)
    cap=agg(np.log1p(np.maximum(0,e['med'][h[:,None],sel]*op[h[:,None]-1,sel])))
    loss=np.minimum(bh[:,-21:],0)
    joint=(loss*r[:,-21:].clip(max=0)).mean(1)
    X=np.column_stack([p5,p21,p63,i5,i21,i63,p21-i21,bread,width,bread-f5,vol,recent,downside,by,
        gap21,p21-gap21,fall,cap,q[h,0]*w[h].sum(1),joint])
    assert np.isfinite(X).all()
    return X,{'V':recent>vol,'T':(p21<0)&(p63<0),'B':(i63<0)&(bread<.5)&(p21<0)}
def estimate(h,X,eff):
    y=eff[:,:,2].mean(1)
    pos=y>=np.log(1.03);neg=y<=np.log(.97)
    matrix=np.column_stack([y,pos,neg,np.where(pos,y,0),np.where(neg,-y,0)])
    n=len(h);paths=np.full((n,3,5),np.nan);sel=np.full(n,-1,int)
    out=np.full((n,5),np.nan);base=out.copy()
    last=np.full(n,-1,int)
    penalty=np.array([.1,1,10.])
    for i,t in enumerate(h):
        cut=np.searchsorted(h,t-28,side='right')
        if cut<12:continue
        assert h[cut-1]+23+5<=t and np.isfinite(matrix[:cut]).all()
        def pred(j):
            a=X[j:cut];m=a.mean(0);s=a.std(0);s[s<1.e-10]=1
            A=(a-m)/s;v=((X[i]-m)/s).clip(-4,4)
            labels=matrix[j:cut];mu=labels.mean(0)
            gram=A.T@A/len(a);cross=A.T@(labels-mu)/len(a)
            bet=np.linalg.solve(gram[None]+penalty[:,None,None]*np.eye(len(s)),cross[None])
            val=mu+v@bet
            val[:,1:3]=val[:,1:3].clip(0,1);val[:,3:]=val[:,3:].clip(min=0)
            return val
        paths[i]=.5*(pred(0)+pred(max(0,cut-36)))
        ind=np.flatnonzero(np.isfinite(paths[:cut,0,0]))
        if len(ind)<8:continue
        # Un'unica penalità scelta solo sul beneficio netto per evitare selezione multipla delle code.
        j=np.argmin(((paths[ind,:,0]-y[ind,None])**2).mean(0))
        out[i]=paths[i,j];base[i]=matrix[:cut].mean(0);sel[i]=j;last[i]=h[cut-1]+23
    pause=out[:,0]>0
    gate={'M':base[:,0]>0,'N':pause,'P':pause&(out[:,1]>=out[:,2])&(out[:,3]>=out[:,4])}
    return gate,dict(X=X,pred=out,baseline=base,sel=sel,last=last,target=matrix)
def learn(e,g,ids,w,q,h,z):
    X,control=features(e,g,ids,w,q,h)
    gate,info=estimate(h,X,z['effects'])
    if g=='FULL':
        for k in [len(h)//3,len(h)//2,len(h)*3//4]:
            alt=z['effects'].copy();alt[h+23>=h[k-1]]=np.nan
            gates,c=estimate(h[:k],X[:k],alt[:k])
            for key in gates:np.testing.assert_array_equal(gates[key],gate[key][:k])
            for key in ['pred','sel','last']:np.testing.assert_array_equal(c[key],info[key][:k])
    return dict(A=np.ones(len(h),bool),**control,**gate),info
