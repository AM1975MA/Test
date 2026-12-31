"""Esame annidato. Origine ogni cinque sedute, blocco esterno di tredici origini."""
import numpy as np,sys,time
from scipy.stats import rankdata
from dati import P,groups
assert __debug__
names=['B','G']+['B+'+str(k) for k in range(1,11)]+['G-'+str(k) for k in range(1,11)]+['inverso','permutato']
lagend=[6,7,22]
def norm(a,mask):
    q=np.where(mask,a,0.);n=mask.sum(1,keepdims=True).clip(min=1)
    q=np.where(mask,q-q.sum(1,keepdims=True)/n,0)
    return q/np.maximum(np.sqrt((q*q).sum(1,keepdims=True)/n),1e-10)
def prepare(X,K):
    mask=np.arange(12)[None,:]<K[:,None]
    x=norm(X[:,:,:31],mask[:,:,None])
    # Le interazioni comuni non vanno cancellate dalla standardizzazione per data.
    x[:,:,19]=x[:,:,1]*X[:,:,33]; x[:,:,20]=x[:,:,3]*X[:,:,34]
    # Permutazione ciclica per data, mai tra gruppi di date diverse.
    i=np.arange(len(K));d=1+(7*i+11)%np.maximum(1,K-1)
    ix=(np.arange(12)+d[:,None])%np.maximum(1,K[:,None])
    placebo=x[i[:,None],ix,11:13]*mask[:,:,None]
    return np.concatenate([x,placebo],2),mask
def specs():
    base=list(range(9));allx=list(range(29));cols=[base,allx]
    cols += [base+[k,k+1] for k in range(9,29,2)]
    cols += [[j for j in allx if j not in (k,k+1)] for k in range(9,29,2)]
    cols += [base+[29,30],base+[31,32]]
    assert len(cols)==len(names)
    return cols
def fit(x,y,K,h,end,limit=None):
    T,J,F=x.shape
    valid=K>=3;w=1./np.maximum(1,K)
    gram=(x.transpose(0,2,1)@x)*w[:,None,None]
    cross=(x.transpose(0,2,1)@y[:,:,None])*w[:,None,None]
    gram=np.cumsum(gram,axis=0);cross=np.cumsum(cross,axis=0)
    gap=end+5
    mature=np.searchsorted(h,h-gap,side='right')
    eligible=np.cumsum(valid)[np.maximum(0,mature-1)]
    first=np.flatnonzero((eligible>=26)&(mature>0))[0]
    # Primo blocco esterno con 26 esiti interni utilizzabili.
    counts=np.r_[0,np.cumsum(valid)]
    ext=np.flatnonzero(counts[mature]-counts[first]>=26)[0]
    b=np.r_[np.arange(first,ext,13),np.arange(ext,T,13)]
    c=mature[b]
    assert np.all(h[c-1]+end+5<=h[b]) and (counts[c]>=26).all()
    # Da first fino a ext le osservazioni sono solo per validazione.
    ids=np.searchsorted(b,np.arange(T),side='right')-1
    lam=np.array([.1,1.,10.])
    out=np.zeros((T,J,len(names)));picks=np.full((T,len(names)),-1,int)
    for si,feat in enumerate(specs()):
        f=np.array(feat);gf=gram[c-1][:,f,:][:,:,f];rhs=cross[c-1][:,f,:]
        mats=gf[:,None,:,:]+(counts[c,None]*lam[None,:])[:,:,None,None]*np.eye(len(f))
        coef=np.linalg.solve(mats,rhs[:,None,:,:])[...,0]
        allpred=x[:,:,f]@coef[ids].transpose(0,2,1)
        allpred[:first]=0
        err=((allpred-y[:,:,None])**2).sum(1)*w[:,None]
        err[:first]=0
        loss=err.cumsum(0)[c-1]
        choose=loss.argmin(1)
        coef1=coef[np.arange(len(b)),choose]
        out[:,:,si]=(x[:,:,f]@coef1[ids,:,None])[:,:,0]
        picks[ext:,si]=choose[ids[ext:]]
    out[:ext]=0
    return out,picks,ext
def rank(x,mask):
    return norm(rankdata(np.where(mask,x,np.inf),axis=1),mask)
def run(m,g):
    with np.load(P/(m+'_'+g+'.npz')) as z:X,K,Y,h,days=[z[k] for k in ('X','K','Y','h','days')]
    x,mask=prepare(X,K)
    ans={}
    for l,end in enumerate(lagend):
        y=norm(Y[:,:,l],mask)
        pred,picks,start=fit(x,y,K,h,end)
        if g=='FULL':
            for t in (123,202,280):
                p0,d0,_=fit(x[:t],y[:t],K[:t],h[:t],end)
                np.testing.assert_allclose(pred[:t],p0,atol=1.e-10,rtol=0.)
                np.testing.assert_array_equal(picks[:t],d0)
        use=(np.arange(len(h))>=start)&(K>=3)&(h+end<len(days))
        a=np.maximum(1,K)[:,None]
        ic=(rank(pred,mask[:,:,None])*rank(y,mask)[:,:,None]).sum(1)/a
        mse=((pred-y[:,:,None])**2).sum(1)/a
        for key,val in dict(ic=ic,mse=mse,use=use,pred=pred[:,:,:2],picks=picks).items():
            ans[key+str(l)]=val
    np.savez(P/(m+'_'+g+'_pred.npz'),**ans)
if __name__=='__main__':
    start=time.time()
    for m in sys.argv[1:]:
        for g in groups:
            while not (P/(m+'_'+g+'.npz')).exists():
                time.sleep(2)
                if time.time()-start>1600:raise RuntimeError('dati mancanti')
            run(m,g)
            if g=='FULL' or g.endswith('B'):print(m,g,round(time.time()-start,1),flush=True)
