"""Small causal convolutional classifiers in NumPy. Adam on date-weighted cross entropy."""
from data7 import *
import sys,time
specs={'T4':([4],0),'T8':([8],0),'T84':([8,4],0),'T84D':([8,4],4),'Dense':([],8),'Own':([4],0),'Mean':([4],0)}
lrs=[.003,.01];epochs=24;seeds=[147,347]
def design(x,name):
    if name=='Dense':return x,None
    u=x[:,:32].reshape(-1,4,8);z=x[:,32:]
    if name=='Own':u=u[:,:,[0,5,7]];z=z[:,[0,1,3]]
    if name=='Mean':u=np.broadcast_to(u.mean(1,keepdims=True),u.shape)
    return window(u),z
def window(x):
    n,t,b=x.shape
    v=np.zeros((n,t,b*2));v[:,1:,:b]=x[:,:-1];v[:,:,b:]=x
    return v.reshape(n*t,-1)
def shape(name):
    filters,h=specs[name];c=3 if name=='Own' else 8
    dims=[]
    for f in filters:dims.append((2*c,f));c=f
    c=2*c+(3 if name=='Own' else 4) if filters else 36
    if h:dims.append((c,h));c=h
    return dims+[(c,1)]
def init(name,seed):
    rng=np.random.default_rng(seed);a=[]
    for n,h in shape(name):a.extend([rng.normal(0,(2/(n+h))**.5,(n,h)),np.zeros(h)])
    a[-2]*=.25
    return a
def forward(a,data,name):
    x,z=data;stack=[];f,h=specs[name];nf=len(f)
    for k in range(nf):
        if k:x=window(x.reshape(-1,4,x.shape[1]))
        y=np.maximum(x@a[2*k]+a[2*k+1],0)
        stack.append((x,y));x=y
    if nf:
        t=x.reshape(-1,4,x.shape[1]);x=np.column_stack([t.mean(1),t[:,-1],z])
    if h:
        y=np.maximum(x@a[-4]+a[-3],0);stack.append((x,y));x=y
    return expit((x@a[-2]+a[-1]).ravel()),(x,stack)
def backward(a,tape,d,name):
    x,stk=tape;f,h=specs[name];g=[None]*len(a)
    def back(x,d,k):
        g[k]=x.T@d+.001*a[k];g[k+1]=d.sum(0)
        if k!=0:return d@a[k].T
    e=back(x,d[:,None],len(a)-2)
    if h:
        x,y=stk.pop();e=back(x,e*(y>0),len(a)-4)
    if f:
        c=f[-1];b=np.repeat(e[:,None,:c]*.25,4,axis=1);b[:,-1]+=e[:,c:2*c]
        e=b.reshape(-1,c)
        for k in range(len(f)-1,-1,-1):
            x,y=stk.pop();e=back(x,e*(y>0),2*k)
            if k:
                c=f[k-1];e=e.reshape(-1,4,2*c);b=e[:,:,c:].copy();b[:,:-1]+=e[:,1:,:c];e=b.reshape(-1,c)
    return g
def path(train,test,y,w,name,lr,seed):
    a=init(name,seed);m=[0]*len(a);v=m.copy();p=[];loss=[]
    for k in range(epochs+1):
        pred,tape=forward(a,train,name)
        loss.append(w@((pred-y)**2))
        if k:p.append(forward(a,test,name)[0])
        if k==epochs:break
        grad=backward(a,tape,w*(pred-y),name)
        for j,g in enumerate(grad):
            m[j]=.9*m[j]+.1*g;v[j]=.999*v[j]+.001*g*g
            a[j]-=lr/(1-.9**(k+1))*m[j]/(np.sqrt(v[j]/(1-.999**(k+1)))+1e-8)
    return np.array(p).T,loss
def gradient():
    rng=np.random.default_rng(77);x=rng.normal(size=(11,36));y=(x[:,3]>0).astype(float);w=np.full(11,1/11)
    for name in specs:
        data=design(x,name);a=init(name,1)
        p,t=forward(a,data,name);g=backward(a,t,w*(p-y),name)
        def fun():
            r=forward(a,data,name)[0]
            return -w@(y*np.log(r)+(1-y)*np.log(1-r))+.0005*sum((z*z).sum() for z in a[::2])
        errs=[]
        for A,B in zip(a,g):
            for i in np.ndindex(A.shape):
                z=A[i];h=1e-6;A[i]=z+h;lo=fun();A[i]=z-h;hi=fun();A[i]=z
                errs.append(abs((lo-hi)/(2*h)-B[i]))
        print(name,len(errs),'%.3g'%max(errs))
        assert max(errs)<1e-6
def run(m,name):
    walk=Walk(m);N=len(walk.j);pred=np.full((N,2,epochs),np.nan);log=np.full((55,2,epochs+1),np.nan)
    variation=np.full_like(pred,np.nan)
    for j in range(10,55):
        tr,te,x,b,y,w=walk.advance(j)
        if len(te)==0:continue
        assert min(y.sum(),len(y)-y.sum())>=1
        train=design(x,name);test=design(b,name)
        for idx,lr in enumerate(lrs):
            results=[path(train,test,y,w,name,lr,seed) for seed in seeds]
            pred[te,idx]=np.mean([z[0] for z in results],axis=0)
            variation[te,idx]=abs(results[0][0]-results[1][0])
            log[j,idx]=np.mean([z[1] for z in results],axis=0)
    assert np.isfinite(pred[walk.j>=10]).all()
    np.savez_compressed('priv7/'+m+'_'+name+'.npz',pred=pred,log=log,variation=variation)
if __name__=='__main__':
    if len(sys.argv)==1:gradient()
    else:
        start=time.time();run(*sys.argv[1:]);print(*sys.argv[1:],round(time.time()-start,1),flush=True)
