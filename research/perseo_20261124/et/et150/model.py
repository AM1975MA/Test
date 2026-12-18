import sys
sys.path.insert(0,'et149')
from measure import *
Q=Path('et150')
opp=np.array([8,9,10,11,12,5,6,7,0,1,2,3,4])
def dataset(m):
    d=inputs(m);a,b=np.nonzero(d['risk']);p=np.load(P/(m+'_panel.npz'))
    _,y,ok=target(d,5);_,near,_=target(d,2)
    d.update(a=a,b=b,edge=np.r_[0,np.bincount(a,minlength=len(ok)).cumsum()],ok=ok,y=y,early=y&~near,g=p['gain'],ph=p['phases'])
    return d
def features(m,d):
    a,b=d['a'],d['b'];c,_,i=load(m)
    xx=X(d['ctx'][a,b],np.load(P/(m+'_panel.npz'))['feat'][a,b])
    lagged=[]
    for h in range(5):
        u=c[i[a]-h,b];v=c[i[a]-h-1,b]
        assert (u>0).all() and (v>0).all()
        lagged.append(np.clip(np.log(u/v)*80,-3,3))
    mask=np.where(d['valid'],d['mask'],0)
    seq=[((prior(mask,h)[a,b,None]&bits)>0) for h in (1,3,5)]
    recent=np.zeros_like(mask)
    for h in range(2,11):recent|=prior(mask,h)
    return np.column_stack([xx,np.array(lagged).T,*seq,(recent[a,b,None]&bits)>0])
def run(m):
    d=dataset(m);x=features(m,d);day=d['day'];edge=d['edge']
    w=np.zeros((3,x.shape[1],13));w[:,0]=-2;acc=np.zeros_like(w)
    scores=np.empty((len(x),3,13),'f');snap={};counts=np.zeros((3,13),int)
    def step(t,w,acc,counts):
        l=t-6
        if l>=0:
            j=d['rows'][l];u=x[edge[l]:edge[l+1]]
            if len(j):
                risk=d['ok'][l,j,None]&((d['risk'][l,j,None]&bits)>0)
                hit=(d['y'][l,j,None]&bits)>0
                g=d['g'][l,j];priceok=np.column_stack([price(g,k) for k in range(13)])
                targets=np.stack([hit,(d['early'][l,j,None]&bits)>0,hit&priceok])
                allowed=np.stack([risk,risk,risk&np.isfinite(g[:,None])])
                counts+=allowed.sum(1)
                grad=u.T@((expit(u@w)-targets)*allowed)/np.maximum(1,allowed.sum(1))[:,None,:]
                acc+=grad**2;w-=.12*grad/np.sqrt(acc+1e-6)
        return expit(x[edge[t]:edge[t+1]]@w).transpose(1,0,2).astype('f')
    for t,date in enumerate(day):
        scores[edge[t]:edge[t+1]]=step(t,w,acc,counts)
        if t==len(day)-1 or day[t+1][:4]!=date[:4]:
            for k,v in zip(['w','acc','counts'],[w,acc,counts]):snap[k+date[:4]]=v.copy()
    assert counts[0].sum()==pd.read_csv(P/'lock.csv').set_index('m').loc[m,'labels']
    np.savez_compressed(Q/(m+'_state.npz'),**snap)
    prev=np.load(Q/(m+'_state.npz'));args=[prev[k+'2025'] for k in ('w','acc','counts')]
    for t in np.flatnonzero(day>='2026'):assert np.array_equal(step(t,*args),scores[edge[t]:edge[t+1]])
    assert all(np.array_equal(u,v) for u,v in zip(args,[w,acc,counts]))
    np.save(Q/(m+'_pred.npy'),scores)
    print(m,len(x),flush=True)
    return [m,len(x),edge[-1]-edge[np.searchsorted(day,'2026')],*counts.sum(1),hashlib.sha256(scores).hexdigest()]
if __name__=='__main__':
    with ProcessPoolExecutor(3) as pool:r=list(pool.map(run,markets))
    pd.DataFrame(r,columns='market rows replay2026 onset early joint sha256'.split()).to_csv(Q/'lock.csv',index=False)
