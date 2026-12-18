from panel import *
from scipy.special import expit
from scipy.spatial.distance import cdist
dims=[5,5,3,2,3,3]
grid=np.indices(dims).reshape(6,-1).T
order=np.argsort(cdist(grid,grid,'sqeuclidean'),axis=1,kind='stable')
rng=np.random.default_rng(149)
leaf=np.zeros((16,len(grid)),int)
for a in range(16):
    for depth in range(6):
        f=rng.integers(6,size=2**depth);cut=rng.integers(1,np.array(dims)[f])
        sel=f[leaf[a]]
        leaf[a]=2*leaf[a]+(grid[np.arange(len(grid)),sel]>=cut[leaf[a]])
leaf+=np.arange(16)[:,None]*64
names=['ref','knn','nb','trees','sgd','jerk','angle','vol','sequence','full']
policies=names+['ref5','ref2','full5','full2','abstain']
offs=np.cumsum([0]+dims[:-1]);B=1+sum(dims)
allow=np.zeros((6,B+6,1));allow[:,:B]=1
for k in range(3):allow[k+1,B+k]=1
allow[4,B+3:]=1;allow[5]=1
def X(ctx,fe):
    z=np.zeros((len(ctx),B+6))
    z[:,0]=1;z[np.arange(len(ctx))[:,None],1+ctx+offs]=1;z[:,B:]=fe
    return z
def initial():
    w=np.zeros((6,B+6,13));w[:,0]=-2
    return dict(tab=empty(),tree=np.zeros((1024,13,2),np.int64),nb=np.zeros((sum(dims),13,2),np.int64),w=w,acc=np.zeros_like(w))
def train(s,d,f,y,ok,t):
    j=d['rows'][t];j=j[ok[t,j]]
    if not len(j):return
    update(s['tab'],d,y,ok,t)
    c=d['ctx'][t,j];xx=X(c,f[t,j])
    risk=(d['risk'][t,j,None]&bits)>0
    hit=risk&((y[t,j,None]&bits)>0)
    val=np.stack([risk,hit],axis=-1).reshape(len(j),26)
    for k in (c+offs).T:np.add.at(s['nb'].reshape(-1,26),k,val)
    code=encode(c)[-1]-offset[-1]
    for k in leaf[:,code]:np.add.at(s['tree'].reshape(-1,26),k,val)
    e=expit(xx@s['w'])*risk-hit
    grad=(xx.T@e)/np.maximum(1,risk.sum(0))*allow
    s['acc']+=grad**2
    s['w']-=.12*grad/np.sqrt(s['acc']+1e-6)
def preds(s,d,f,t):
    j=d['rows'][t];c=d['ctx'][t,j];xx=X(c,f[t,j])
    ref=predict(s['tab'],d,t)[-1]
    n,u=s['tab'][0].T;base=(u+.5)/(n+1)
    lp=np.log((u+.5)/(n-u+.5))+np.zeros_like(ref)
    for count,dim in zip((c+offs).T,dims):
        a,b=s['nb'][count].transpose(2,0,1)
        lp+=np.log((b+1)/(u+dim))-np.log((a-b+1)/(n-u+dim))
    codes,ix=np.unique(encode(c)[-1]-offset[-1],return_inverse=True)
    tb=s['tree'][leaf[:,codes]]
    trees=((tb[:,:,:,1]+100*base)/(tb[:,:,:,0]+100)).mean(0)[ix]
    counts=s['tab'][offset[-1]:]
    has=counts[:,:,0].sum(1)>0
    nearest=order[codes]
    if has.sum():
        width=min(32,has.sum())
        near=nearest[has[nearest]].reshape(len(codes),-1)[:,:width]
        a,b=counts[near].sum(axis=1).transpose(2,0,1)
        knn=((b+100*base)/(a+100))[ix]
    else:knn=np.broadcast_to(base,ref.shape)
    return np.concatenate([np.stack([ref,knn,expit(lp),trees]),expit(xx@s['w'])])
def emit(m):
    d=inputs(m);day=d['day'];T,N=d['mask'].shape
    f=np.load(P/(m+'_panel.npz'))['feat']
    _,y,ok=target(d,5);s=initial()
    recorded=np.load(O/(m+'_alerts.npz'))['5']
    alarms=np.zeros((T,N,len(policies)),np.uint16)
    until=np.zeros((N,13),int)
    digest=hashlib.sha256();trace=[];snap={}
    scores=np.lib.format.open_memmap(P/(m+'_scores.npy'),mode='w+',dtype='float32',shape=(sum(map(len,d['rows'])),10,13))
    cursor=0
    for t in range(T):
        if t>=6:train(s,d,f,y,ok,t-6)
        if t==T-1 or day[t][:4]!=day[t+1][:4]:
            for k,v in dict(**s,until_before=until).items():snap[k+day[t][:4]]=v.copy()
        j=d['rows'][t]
        trace.append(s['tab'][0].copy())
        if not len(j):continue
        probs=preds(s,d,f,t)
        scores[cursor:cursor+len(j)]=probs.transpose(1,0,2);cursor+=len(j)
        digest.update(probs.tobytes())
        risk=(d['risk'][t,j,None]&bits)>0
        # Stable descending order, using only eligible candidates.
        idx=np.argsort(-np.where(risk,probs,-1),axis=1,kind='stable')
        ranks=np.empty_like(idx)
        np.put_along_axis(ranks,idx,np.arange(len(j))[None,:,None],axis=1)
        n=risk.sum(0)
        flags=ranks<((n+9)//10)
        assert np.array_equal((flags[0]*bits).sum(1),recorded[t,j])
        extra=[ranks[a]<((n+q-1)//q) for a in [0,-1] for q in [20,50]]
        abstain=flags[-1]&(probs[-1]>=.3)&(until[j]<=t)
        until[j]=np.where(abstain,t+6,until[j])
        allf=np.concatenate([flags,np.stack(extra+[abstain])])
        alarms[t,j]=(allf*bits).sum(axis=2).T
    scores.flush()
    np.savez_compressed(P/(m+'_archive.npz'),**snap,trace=np.stack(trace),alarms=alarms,until=until)
    print(m,cursor,flush=True)
    return [m,cursor,day[-1],day[-2],s['tab'][0,:,0].sum(),digest.hexdigest(),hashlib.sha256(scores).hexdigest()]
if __name__=='__main__':
    with ProcessPoolExecutor(3) as pool:r=list(pool.map(emit,markets))
    write(pd.DataFrame(r,columns='m rows asof last_mature labels sha256 sha_scores'.split()),'lock')
