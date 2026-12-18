import sys
sys.path.insert(0,'et150')
from model import *
Z=Path('et151')
def data(m):
    d=dataset(m);good=d['valid']&(d['fam']>=0)
    d['rows']=[np.flatnonzero(r) for r in good];a,b=np.nonzero(good)
    d.update(a=a,b=b,edge=np.r_[0,np.bincount(a,minlength=len(good)).cumsum()])
    return d
def train151(m):
    d=data(m);a,b=d['a'],d['b'];day=d['day'];edge=d['edge']
    x=features(m,d);n=x.shape[1];p=B+6
    cols=[p,p+1,p+2,B+3,B+4];z=x[:,cols]
    med=np.empty_like(z);breadth=np.empty_like(z)
    for i,j in zip(edge[:-1],edge[1:]):
        if i<j:med[i:j]=np.median(z[i:j],0);breadth[i:j]=(z[i:j]>0).mean(0)-.5
    x=np.column_stack([x,med,breadth,z-med,np.abs(z-med),z*med])
    # magnitude, four conditional directions, direct up/down, two error weighted conditional heads
    w=np.zeros((x.shape[1],9));w[0,[0,5,6]]=[-2,-3,-3];acc=w*0
    mask=np.ones_like(w);mask[p:,1]=0;mask[n:,2]=0;mask[p:n,3]=0
    counts=np.zeros(3,int);state={};scores=np.empty((len(x),10),'f');hard=np.zeros((len(x),2),bool)
    g=d['g'][a,b];lab=np.stack([abs(g)>=.04,g>=.04,g<=-.04],1)
    def step(t,w,acc,counts):
        if t>=6:
            h=slice(edge[t-6],edge[t-5]);ok=np.isfinite(g[h])
            if ok.any():
                u=x[h][ok];e,r,l=lab[h][ok].T;counts+=lab[h][ok].sum(0)
                y=np.column_stack([e,r,r,r,r,r,l,r,l])
                weight=np.ones(y.shape);weight[:,1:5]=e[:,None]
                weight[:,7:]+=2*(hard[h][ok]&~y[:,7:]|np.column_stack([l,r]))
                grad=(u.T@((expit(u@w)-y)*weight))*mask/np.maximum(1,weight.sum(0))
                acc+=grad**2;w-=.12*grad/np.sqrt(acc+1e-6)
        sl=slice(edge[t],edge[t+1]);v=expit(x[sl]@w)
        return np.column_stack([v,np.full(len(v),(counts[1]+1)/(counts[0]+2))]).astype('f')
    for t,date in enumerate(day):
        sl=slice(edge[t],edge[t+1]);s=step(t,w,acc,counts);scores[sl]=s
        if len(s):hard[sl]=np.argsort(np.argsort(-s[:,5:7],axis=0,kind='stable'),axis=0)<((len(s)+9)//10)
        if t==len(day)-1 or day[t+1][:4]!=date[:4]:
            for k,v in zip(['w','acc','counts'],[w,acc,counts]):state[k+date[:4]]=v.copy()
            state['pending'+date[:4]]=hard[edge[max(t-5,0)]:edge[t+1]].copy()
    np.savez_compressed(Z/(m+'_state.npz'),**state)
    prev=np.load(Z/(m+'_state.npz'));args=[prev[k+'2025'] for k in ('w','acc','counts')]
    first=np.searchsorted(day,'2026')
    hard[:]=False;hard[edge[first-6]:edge[first]]=prev['pending2025']
    for t in range(first,len(day)):
        sl=slice(edge[t],edge[t+1]);s=step(t,*args);assert np.array_equal(s,scores[sl])
        hard[sl]=np.argsort(np.argsort(-s[:,5:7],axis=0,kind='stable'),axis=0)<((len(s)+9)//10)
    assert all(np.array_equal(u,v) for u,v in zip(args,[w,acc,counts]))
    assert np.isfinite(scores).all()
    np.save(Z/(m+'_scores.npy'),scores)
    return [m,len(x),sum(day[a]>='2024'),len(x)-edge[first],*counts,hashlib.sha256(scores).hexdigest()]
if __name__=='__main__':
    with ProcessPoolExecutor(3) as pool:r=list(pool.map(train151,markets))
    pd.DataFrame(r,columns='m rows test replay extremes up down digest'.split()).to_csv(Z/'lock.csv',index=False)
