import sys
sys.path.insert(0,'p9')
from select9 import *
def write(rows,f):pd.DataFrame(rows).to_csv('p10/'+f+'.csv',index=False,float_format='%.12g')
def cal(x,t):
    v=np.clip(x,1e-12,1-1e-12)
    return 1/(1+((1-v)/v)**(1/t))
def join(a,b):return np.stack([a*(1-b),1-a,a*b],1)
def choose(x,y,t):
    w=1/np.bincount(t)[t];w/=w.sum()
    def loss(T):
        z=cal(x,T)
        return -w@np.log(np.where(y,z,1-z).clip(1e-12))
    return min((loss(T),abs(T-1),T) for T in (1.,.75,1.5))
def run(m):
    q=load('priv9/'+m+'.npz');cut,ptr,ids,Y=[q[k] for k in ['cut','ptr','ids','y']]
    t=np.repeat(np.arange(10,55),np.diff(ptr)[10:])
    y=Y[cut[t],ids[ptr[10]:]]
    count=np.stack([(Y==i).sum(1) for i in range(3)],1)
    n=count.sum(1);daily=count/n.clip(1)[:,None]
    F=np.array([(1+daily[:d-19].sum(0))/(3+(n[:d-19]>0).sum()) for d in cut])
    tr=[];rows=[];r={}
    for mode in 'ABP':
        for seed in (147,347):
            a=load('priv10/'+m+'_'+mode+str(seed)+'.npz')
            assert a['p'].shape==(len(y),2) and len(a['trace'])==52
            for j,ep,steps,ndays,last,loss,lr in a['trace']:
                j=int(j);end=cut[j]-19;cs=count[:end]
                valid=cs.sum(1) if mode=='A' else cs[:,0]+cs[:,2]
                assert last+19<cut[j] and ndays==(valid>0).sum()
                tr.append(dict(area=m,model=mode,seed=seed,origin=j,epoch=int(ep),steps=int(steps),days=int(ndays),examples=valid.sum(),last=int(last),trainLL=loss,lr=lr))
            r[mode+str(seed)]=a['p'][:,1].astype(float)
            r['I'+mode+str(seed)]=a['zero'][:,1].astype(float)
        for k in [mode,'I'+mode]:r[k]=(r[k+'147']+r[k+'347'])/2
    pairs={'P10':('A','B'),'Shuffle':('A','P'),'Init':('IA','IB'),'S147':('A147','B147'),'S347':('A347','B347')}
    preds=[];labels=[];sides=[]
    for j in range(21,55):
        ix=np.flatnonzero(t==j);va=np.flatnonzero((cut[t]+19<cut[j])&(y>=0))
        v=t[va];w=1/np.bincount(v)[v];w/=w.sum()
        assert len(set(v))>=9 and np.all(v<j) and cut[max(v)]+19<cut[j]
        ev=va[y[va]!=1];assert len(np.unique(y[ev]))==2
        ps=[];hs=[];ss=[]
        for name,(u,z) in pairs.items():
            la,_,ta=choose(r[u][va],y[va]!=1,v)
            lb,_,tb=choose(r[z][ev],y[ev]==2,t[ev])
            def dist(i):return join(cal(r[u][i],ta),cal(r[z][i],tb))
            pr=dist(va)
            ba,al=max((bacc(y[va],(pr/(F[v]**al)).argmax(1),w),-al) for al in (0.,.5,1.))
            al=-al;p=dist(ix);s=p/(F[j]**al)
            ps.append(p);hs.append(s.argmax(1));ss.append(2*(s[:,2]>s[:,0]).astype(int))
            rows.append(dict(area=m,model=name,date=q['dates'][j],origin=j,cut=cut[j],last_label=cut[max(v)]+19,inner_dates=len(set(v)),n=len(va),extremes=len(ev),TA=ta,TB=tb,alpha=al,LL_A=la,LL_B=lb,BA=ba))
        preds.append(np.stack(ps,1));labels.append(np.stack(hs,1));sides.append(np.stack(ss,1))
    p=np.vstack(preds);h=np.vstack(labels);side=np.vstack(sides)
    assert np.isfinite(p).all() and (h>=0).all()
    np.testing.assert_allclose(p.sum(2),1,atol=1e-10)
    old=load('priv9/'+m+'_locked.npz')
    np.testing.assert_array_equal(old['ids'],ids[ptr[21]:]);np.testing.assert_array_equal(old['month'],t[t>=21]-21)
    i=list(old['names']).index('G');h9=old['label'][:,i]
    h=np.column_stack([h,h9,np.where(h9==1,1,side[:,0])])
    p=np.concatenate([p,old['p'][:,i:i+1],p[:,:1]],1)
    np.savez_compressed('priv10/'+m+'_locked.npz',p=p,label=h,names=list(pairs)+['P9','Fixed9'],month=old['month'],ids=old['ids'])
    write(tr,'train_'+m);write(rows,'choices_'+m);print(m,p.shape)
if __name__=='__main__':
    check('input','data','paths','locked')
    for m in areas:run(m)
