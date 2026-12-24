from fit8 import *
from scipy.optimize import minimize
from scipy.special import softmax, logsumexp
def logistic(X,B,y,w):
    x=np.column_stack([X.numpy(),np.ones(len(X))]);b=np.column_stack([B.numpy(),np.ones(len(B))])
    Y=np.eye(3)[y]
    def obj(vec):
        a=vec.reshape(-1,3);z=x@a;g=x.T@(w[:,None]*(softmax(z,axis=1)-Y));g[:-1]+=.1*a[:-1]
        return w@(logsumexp(z,axis=1)-(z*Y).sum(1))+.05*(a[:-1]**2).sum(),g.ravel()
    res=minimize(obj,np.zeros(x.shape[1]*3),method='L-BFGS-B',jac=True,options={'ftol':1e-12,'gtol':1e-8,'maxiter':400})
    assert res.success or abs(res.jac).max()<1e-5
    return softmax(b@res.x.reshape(-1,3),axis=1)
check('input','data','paths')
trace=[];curves=[]
for m in areas:
    q=load('priv8/'+m+'.npz');n=len(q['ids']);ptr=q['ptr'];y=q['y']
    paths={k:load('priv8/'+m+'_'+k+'.npz') for k in models}
    names=['Freq','LogG']+models+['G_init','G_1','G_64']
    predictions=np.full((n,len(names),3),np.nan)
    for j in range(21,55):
        tr,te,w,u=dateset(q,j);va=tr[u>=10];v=q['j'][va]
        assert q['cut'][max(v)]+19<q['cut'][j]
        W=1/np.bincount(v)[v];W/=W.sum()
        freq=(np.bincount(y[tr],weights=w,minlength=3)*len(set(u))+1)/(len(set(u))+3)
        predictions[te,0]=freq
        X,B=standard(q,'G',tr,te,w)
        predictions[te,1]=logistic(X,B,y[tr],w)
        for k,a in paths.items():
            raw=a['p'];chosen=raw[va,:,y[va]];ll=W@(-np.log(chosen.clip(1e-12)))
            h=np.flatnonzero(ll<=ll.min()+.001)[0]
            predictions[te,names.index(k)]=raw[te,h]
            if k=='G':predictions[te,-3:]=raw[te][:,[0,1,-1]]
            trace.append(dict(area=m,model=k,date=q['dates'][j],cut=q['cut'][j],end=q['cut'][max(u)]+19,n_train=len(tr),n_val=len(va),months=len(set(v)),n_test=len(te),epoch=levels[h],steps=a['train'][j,h,1],train=a['train'][j,h,0],val=ll[h],val0=ll[0],val64=ll[-1]))
            for i,ep in enumerate(levels):curves.append(dict(area=m,date=q['dates'][j],model=k,epoch=ep,fit=a['train'][j,i,0],steps=a['train'][j,i,1],val=ll[i],selected=int(i==h)))
    p=predictions[ptr[21]:];assert np.isfinite(p).all()
    np.testing.assert_allclose(p.sum(2),1,atol=2e-6)
    p=p/p.sum(2,keepdims=True)
    rel=p/p[:,0:1,:]
    label=rel.argmax(2);label[:,0]=p[:,0].argmax(1)
    np.savez_compressed('priv8/'+m+'_locked.npz',p=p,label=label,names=names,ids=q['ids'][ptr[21]:],month=q['j'][ptr[21]:]-21)
    print(m,len(p))
save(trace,'choices');save(curves,'traces')
