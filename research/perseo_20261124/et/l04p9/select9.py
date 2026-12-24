from daily import *
from scipy.special import softmax
def temp(p,T):return softmax(np.log(p.clip(1e-12))/T,axis=1)
def bacc(y,h,w):
    den=np.bincount(y,weights=w,minlength=3)
    assert den.min()>0
    return (np.bincount(y,weights=w*(y==h),minlength=3)/den).mean()
def main(m):
    q=load('priv9/'+m+'.npz');cut,ptr,ids,Y=[q[k] for k in ['cut','ptr','ids','y']]
    sizes=np.diff(ptr);t=np.repeat(np.arange(10,55),sizes[10:])
    y=np.concatenate([Y[cut[j],ids[ptr[j]:ptr[j+1]]] for j in range(10,55)])
    count=np.stack([(Y==i).sum(1) for i in range(3)],1)
    n=count.sum(1);daily=count/n.clip(1)[:,None]
    F=np.array([(1+daily[:d-19].sum(0))/(3+(n[:d-19]>0).sum()) for d in cut])
    np.testing.assert_allclose(F.sum(1),1)
    rows=[];train=[];raw={};fits={}
    for k in ['G','D','U','P']:
        z=[]
        for seed in [147,347]:
            a=load('priv9/'+m+'_'+k+str(seed)+'.npz')
            assert len(a['p'])==len(t) and np.isfinite(a['p']).all()
            assert np.all(a['trace'][:,4]+19<cut[a['trace'][:,0].astype(int)])
            for j,ep,steps,ndays,last,loss,lr in a['trace']:
                train.append(dict(area=m,model=k,seed=seed,origin=int(j),epoch=int(ep),steps=int(steps),days=int(ndays),last=int(last),trainLL=loss,lr=lr))
            z.append(a)
        raw[k]=.5*(z[0]['p'].astype(float)+z[1]['p'])
        if k=='G':
            raw['Init']=.5*(z[0]['zero'].astype(float)+z[1]['zero'])
            raw['S147']=z[0]['p'].astype(float);raw['S347']=z[1]['p'].astype(float)
    names=['Freq','G','D','U','P','Init','S147','S347','G_raw']
    P=np.full((len(t),len(names),3),np.nan);H=np.full((len(t),len(names)),-1,int)
    for j in range(21,55):
        ix=np.flatnonzero(t==j);va=np.flatnonzero((cut[t]+19<cut[j])&(y>=0))
        v=t[va];w=1/np.bincount(v)[v];w/=w.sum()
        assert len(set(v))>=9 and np.all(v<j) and cut[max(v)]+19<cut[j]
        P[ix,0]=F[j];H[ix,0]=F[j].argmax()
        for i,k in enumerate(names[1:],1):
            p=raw[k if k!='G_raw' else 'G'];z=p[va];u=y[va]
            ts=[1.,.75,1.5] if k!='G_raw' else [1.]
            opts=[]
            for T in ts:
                pr=temp(z,T);loss=-w@np.log(pr[np.arange(len(va)),u].clip(1e-12))
                opts.append((loss,abs(T-1),T))
            loss,_,T=min(opts);pr=temp(z,T)
            options=[(bacc(u,(pr/(F[v]**alpha)).argmax(1),w),-alpha) for alpha in ([0.,.5,1.] if k!='G_raw' else [1.])]
            ba,alpha=max(options);alpha=-alpha
            P[ix,i]=temp(p[ix],T);H[ix,i]=(P[ix,i]/F[j]**alpha).argmax(1)
            rows.append(dict(area=m,date=q['dates'][j],origin=j,cut=cut[j],last_label=cut[max(v)]+19,inner_dates=len(set(v)),n=len(va),
                  model=k,T=T,alpha=alpha,innerLL=loss,innerBA=ba,neg=F[j,0],central=F[j,1],pos=F[j,2]))
    take=t>=21;P=P[take];H=H[take]
    assert np.isfinite(P).all() and (H>=0).all()
    np.testing.assert_allclose(P.sum(2),1,atol=1e-10)
    r=load('priv2/'+m+'.npz')
    assert np.array_equal(ids[ptr[21]:],r['X'][:,1]) and np.array_equal(t[take]-21,r['X'][:,-1])
    np.savez_compressed('priv9/'+m+'_locked.npz',p=P,label=H,names=names,month=t[take]-21,ids=ids[ptr[21]:])
    save(rows,'choices_'+m);save(train,'train_'+m)
    print(m,P.shape)
if __name__=='__main__':
    check('input','data','paths')
    for m in areas:main(m)
