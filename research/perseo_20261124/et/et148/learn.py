from tag import *
from concurrent.futures import ProcessPoolExecutor
H=[1,3,5,10,21,42,63,610]
sizes=[1,5,25,15,10,15,15,1350]
offset=np.cumsum([0]+sizes[:-1])
def inputs(m):
    d=dict(np.load(O/(m+'_daily.npz')))
    mask=d['mask'];valid=d['valid'];good=valid&(d['fam']>=0)
    d['risk']=np.where(good&prior(good,1),8191^(mask|prior(mask,1)),0).astype('uint16')
    d['start']=np.where(valid&prior(valid,1)&prior(valid,2),mask&~(prior(mask,1)|prior(mask,2)),0).astype('uint16')
    d['rows']=[np.flatnonzero(r) for r in d['risk']]
    return d
def target(d,h):
    end=10 if h==610 else h
    y=np.zeros_like(d['mask']);ok=np.ones_like(d['valid'])
    for j in range(1,end+1):
        ok[:-j]&=d['valid'][j:];ok[-j:]=False
        if h!=610 or j>=6:y[:-j]|=d['start'][j:]
    return end,y,ok
def encode(ctx):
    z,b,m,e,w,s=ctx.astype(np.int32).T
    return np.array([z*0,z,z*5+b,z*3+m,z*2+e,z*3+w,z*3+s,((((z*5+b)*3+m)*2+e)*3+w)*3+s])+offset[:,None]
def empty():return np.zeros((sum(sizes),13,2),dtype=np.int64)
def update(state,d,y,ok,t):
    j=d['rows'][t];j=j[ok[t,j]]
    if not len(j):return
    risk=(d['risk'][t,j,None]&bits)>0
    values=np.stack([risk,risk&((y[t,j,None]&bits)>0)],axis=-1).reshape(len(j),26)
    code=encode(d['ctx'][t,j])
    for c in code:np.add.at(state.reshape(-1,26),c,values)
def predict(state,d,t):
    j=d['rows'][t];code=encode(d['ctx'][t,j])
    n,u=state[code].transpose(3,0,1,2)
    base=(u[0]+.5)/(n[0]+1)
    trend=(u[1]+100*base)/(n[1]+100)
    single=(u[2:7]+100*trend)/(n[2:7]+100)
    full=(u[7]+100*single.mean(0))/(n[7]+100)
    return np.concatenate([base[None],trend[None],single,full[None]],axis=0)
def alert(p,risk):
    x=np.where(risk,p,-1.)
    n=(risk.sum(axis=0)+9)//10
    threshold=np.sort(x,axis=0)[-np.maximum(n,1),np.arange(13)]
    tie=x==threshold;above=x>threshold
    return risk&(above|(tie&(tie.cumsum(0)<=n-above.sum(0))))
def lock(m):
    d=inputs(m);day=d['day'];T,N=d['mask'].shape
    locked=[];states={};alarms={};traces={}
    for h in H:
        end,y,ok=target(d,h);state=empty()
        alarms[h]=np.zeros((T,N),np.uint16)
        digest=hashlib.sha256();trace=[]
        for t in range(T):
            l=t-end-1
            if l>=0:update(state,d,y,ok,l)
            if t==T-1 or day[t][:4]!=day[t+1][:4]:states['h%d_%s'%(h,day[t][:4])]=state.copy()
            j=d['rows'][t]
            trace.append(state[0].copy())
            if not len(j):continue
            pp=predict(state,d,t)
            digest.update(pp.tobytes())
            risk=(d['risk'][t,j,None]&bits)>0
            alarms[h][t,j]=(alert(pp[-1],risk)*bits).sum(axis=1)
        traces[str(h)]=np.stack(trace)
        locked.append([m,h,T,day[-1],day[-2],state[0,:,0].sum(),state[0,:,1].sum(),digest.hexdigest()])
        print(m,h,flush=True)
    np.savez_compressed(O/(m+'_states.npz'),**states)
    np.savez_compressed(O/(m+'_alerts.npz'),**{str(k):v for k,v in alarms.items()})
    np.savez_compressed(O/(m+'_trace.npz'),**traces)
    return locked
if __name__=='__main__':
    with ProcessPoolExecutor(3) as pool:r=list(pool.map(lock,markets))
    save(pd.DataFrame(sum(r,[]),columns='m horizon sessions asof last_mature train_tag_days positives sha256'.split()),'lock')
