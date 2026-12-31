"""Modelli storici e controlli. La data h non usa alcun esito oltre h-5."""
from rami import *
from apprendi import features
TAGS6=['Z','I150','M','V','J','D','U','R','D0']
def design(e,g,ids,w,q,a):
    h=a['h'];X,_=features(e,g,ids,w,q,h)
    wt=w[h]/w[h].sum(1,keepdims=True)
    sel=np.clip(ids[h],0,e['op'].shape[1]-1)
    ix=h[:,None]+np.arange(-63,0)
    x=np.nan_to_num(e['r'][ix[:,:,None],sel[:,None,:]])
    r=(x*wt[:,None,:]).sum(2)
    b=np.nan_to_num(e['r'][ix,int(e['bm'])])
    cov=np.mean((r-r.mean(1)[:,None])*(b-b.mean(1)[:,None]),axis=1)
    beta=cov/np.maximum(b.var(1),1.e-10)
    corr=cov/np.maximum(b.std(1)*r.std(1),1.e-10)
    V=np.column_stack([q[h,1],q[h].sum(1),X[:,[10,11,12,13,19]],beta,corr,(r-b)[:,-21:].std(1)])
    D=np.column_stack([V,X[:,[0,1,2,3,4,5,6,7,8,9,14,15,16,17,18]],np.log1p(a['age']),a['last']])
    assert np.isfinite(D).all()
    return V,D
def ridge(h,x,y):
    # Le due azioni d'una stessa data non possono convalidarsi a vicenda.
    assert (np.diff(h)>=0).all()
    n=len(h);raw=np.full((n,3),np.nan);sel=np.full(n,-1,int)
    out=np.full(n,np.nan);mean=out.copy()
    grid=np.array([.1,1.,10.]);penalty=grid[:,None,None]*np.eye(x.shape[1])
    counts=np.searchsorted(h,h-17,side='right')
    for i,c in enumerate(counts):
        if c<16:continue
        assert h[c-1]+12<=h[i]-5 and np.isfinite(y[:c]).all()
        f=x[:c];mu=f.mean(0);sd=f.std(0);sd[sd<1.e-10]=1.
        A=(f-mu)/sd;v=np.clip((x[i]-mu)/sd,-4,4)
        yt=y[:c];m=yt.mean()
        gram=A.T@A/c;cross=A.T@(yt-m)/c
        theta=np.linalg.solve(gram[None]+penalty,cross[None,:,None])[:,:,0]
        raw[i]=m+theta@v
        good=np.isfinite(raw[:c,0])
        if good.sum()<8:continue
        loss=np.mean((raw[:c][good]-yt[good,None])**2,axis=0)
        sel[i]=np.argmin(loss);out[i]=raw[i,sel[i]];mean[i]=m
    return out,mean,sel,counts
def predict(h,size,V,D,eff):
    y=eff[:,:,:,0].mean(2);can=size>0
    a={t:np.full(size.shape,np.nan) for t in ['M','V','D','J','lambdaD','lambdaV','lambdaJ','num']}
    for j in range(2):
        ix=can[:,j]
        for tag,x in [('D',D),('V',V)]:
            pred,m,s,c=ridge(h[ix],x[ix],y[ix,j])
            a[tag][ix,j]=pred;a['lambda'+tag][ix,j]=s;a['num'][ix,j]=c;a['M'][ix,j]=m
    i,j=np.where(can)
    p,m,s,c=ridge(h[i],D[i],y[i,j]*(1-2*j))
    a['J'][i,j]=p*(1-2*j);a['lambdaJ'][i,j]=s
    return a
def choose(p):
    choices={}
    for tag in TAGS6[2:]:
        pred=p['D' if tag in ('D0','U','R') else tag]
        x=np.where(np.isfinite(pred),pred,-np.inf)
        if tag=='U':x[:,1]=-np.inf
        if tag=='R':x[:,0]=-np.inf
        u,r=x.T;bound=0 if tag=='D0' else 10
        choices[tag]=np.where((u>r)&(u>bound),1,np.where((r>u)&(r>bound),-1,0))
    return choices
def plans(q,w,a,choices):
    I,h,end,size,age,last=calendar(q,w)
    for k,v in zip(['h','end','size','age','last'],[h,end,size,age,last]):np.testing.assert_array_equal(a[k],v)
    obj=dict(Z=q,I150=I)
    for tag,act in choices.items():
        z=I.copy()
        for i in np.flatnonzero(act):
            x=size[i,int(act[i]<0)];assert x>0
            move(z,h[i],end[i],x*act[i])
        np.testing.assert_array_equal(z.sum(1),q.sum(1));assert z.min()>=0;obj[tag]=z
    return obj
def estimate(e,g):
    m=e['m'];ids,w,q=[e['pp'][g+'_Z_'+k] for k in ('ids','w','q')]
    a=load(D6/f'{m}_{g}_rami.npz');h=a['h']
    V,D=design(e,g,ids,w,q,a)
    p=predict(h,a['size'],V,D,a['eff']);choices=choose(p);obj=plans(q,w,a,choices)
    if g=='FULL':
        for cut in e['mo'][[24,36,48,60,72]]:
            # A prezzi, piani ed esiti troncati la scelta storica non cambia.
            sub={k:v[h<cut].copy() for k,v in a.items()}
            sub['eff'][sub['h']+12>=cut]=np.nan
            e0=dict(e,**{k:e[k][:cut] for k in ('r','sum','cnt','op','overnight','med')})
            u,v=design(e0,g,ids[:cut],w[:cut],q[:cut],sub)
            np.testing.assert_array_equal(v,D[h<cut])
            p0=predict(sub['h'],sub['size'],u,v,sub['eff'])
            for k in p:np.testing.assert_allclose(p0[k],p[k][h<cut],rtol=0,atol=1.e-8)
            sub['end']=np.minimum(sub['end'],cut)
            short=plans(q[:cut],w[:cut],sub,choose(p0))
            for k in obj:np.testing.assert_array_equal(short[k],obj[k][:cut])
    np.savez(D6/f'{m}_{g}_stime.npz',X=D,**p,**{'act'+k:v for k,v in choices.items()})
    return obj
if __name__=='__main__':
    t=time.time()
    for m in AREAS:
        e=area(m);market(e)
        for g in G:
            if not (D6/f'{m}_{g}_stime.npz').exists():estimate(e,g)
            print(m,g,round(time.time()-t,1),flush=True)
