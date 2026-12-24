from data8 import *
import time
import torch as T
T.set_num_threads(1)
levels=[0,1,2,4,8,16,32,48,64]
models=['G','G0','R','D','GD']
def dateset(q,j):
    t=q['j'];idx=np.flatnonzero((q['cut'][t]+19<q['cut'][j])&(q['y']>=0))
    te=np.flatnonzero(t==j);u=t[idx]
    assert len(set(u))>=8 and u.max()<j and q['cut'][u.max()]+19<q['cut'][j]
    w=1/np.bincount(u)[u];w/=w.sum()
    return idx,te,w,u
def standard(q,k,tr,te,w):
    X=q[k][tr];mu=w@X;sd=np.sqrt(w@((X-mu)**2));sd[sd<1e-6]=1
    return [T.from_numpy(((z-mu)/sd).clip(-5,5).astype('f')) for z in [X,q[k][te]]]
def fit(X,B,Y,w,t,seed):
    rng=np.random.default_rng(seed);d=X.size(1)
    A=[T.from_numpy(rng.normal(0,np.sqrt(2/(d+8)),(d,8)).astype('f')),T.zeros(8),
       T.from_numpy(rng.normal(0,.15,(8,3)).astype('f')),T.zeros(3)]
    def f(x):
        h=T.tanh(x@A[0]+A[1]);return h,T.softmax(h@A[2]+A[3],dim=1)
    U=[T.zeros_like(a) for a in A];V=[T.zeros_like(a) for a in A]
    dates=np.unique(t);chunks=np.array_split(dates,int(np.ceil(len(dates)/6)))
    batches=[]
    for group in chunks:
        s=slice(t.searchsorted(group[0]),t.searchsorted(group[-1],'right'))
        batches.append((X[s],Y[s],w[s,None]*len(dates)/len(group)))
    n=0;out=[];trace=[]
    for ep in range(65):
        if ep in levels:
            out.append(f(B)[1].numpy())
            trace.append((-(w*(Y*T.log(f(X)[1].clamp_min(1e-12))).sum(1)).sum().item(),n))
        if ep==64:break
        lr=.003*(.5**(int(ep>=16)+int(ep>=32)))
        for b in rng.permutation(len(batches)):
            x,y,z=batches[b];n+=1
            h,p=f(x);e=(p-y)*z;g=(e@A[2].T)*(1-h*h)
            grad=[x.T@g+.001*A[0],g.sum(0),h.T@e+.001*A[2],e.sum(0)]
            for a,u,v,da in zip(A,U,V,grad):
                u.mul_(.9).add_(da,alpha=.1);v.mul_(.999).addcmul_(da,da,value=.001)
                a.addcdiv_(u,(v/(1-.999**n)).sqrt_().add_(1e-8),value=-lr/(1-.9**n))
    return np.stack(out,1),np.array(trace)
def main(m,k):
    start=time.time();q=load('priv8/'+m+'.npz');N=len(q['y']);p=np.full((N,len(levels),3),np.nan,dtype='f')
    train=np.full((55,len(levels),2),np.nan)
    for j in range(10,55):
        tr,te,w,u=dateset(q,j);X,B=standard(q,k,tr,te,w)
        Y=T.eye(3)[q['y'][tr]];W=T.tensor(w,dtype=T.float32)
        a,b=[fit(X,B,Y,W,u,s) for s in [147,347]]
        p[te]=(a[0]+b[0])/2;train[j]=(a[1]+b[1])/2
        if j in [20,35,54]:print(m,k,j,round(time.time()-start,1),flush=True)
    np.testing.assert_allclose(p[q['j']>=10].sum(2),1,atol=2e-6)
    np.savez_compressed('priv8/'+m+'_'+k+'.npz',p=p,train=train)
if __name__=='__main__':main(*sys.argv[1:])
