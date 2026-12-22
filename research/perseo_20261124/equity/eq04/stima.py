from ciclo import *
def features(L,W,A,m):
    blocks=[L]
    for i,lev in enumerate('TCM'):
        if m=='W' or lev in m[1:]:
            blocks.append(W[:,:,i,:])
            if i:blocks.append(A[:,:,i-1:i])
    return np.ascontiguousarray(np.concatenate(blocks,axis=2))
def train(X,k,cal,op,init):
    # op e X già troncati. L'apertura odierna è ignota.
    assert len(op)==k and len(X)==len(cal) and cal[-1]==k
    valid=cal[cal+21<k]
    assert len(valid)>=12 and np.array_equal(valid,cal[:len(valid)])
    y=op[valid+21]/op[valid]-1
    assert np.isfinite(y).all()
    lab=bins(y)
    means=np.array([np.clip(y[lab==l],-1,1).mean() for l in range(7)])
    Y=np.eye(7)[lab.ravel()]
    w,err=model(X[:len(valid)].reshape(-1,X.shape[-1]),Y,init)
    prob=softmax(X[-1]@w,axis=1)
    assert np.isfinite(means).all() and np.isfinite(prob).all()
    return w,prob,means,valid,err
def run():
    data=np.load(tmp/'input.npz')
    L,W,A=data['L'],data['W'],data['A']
    logs=[]
    for mode in modes:
        X=features(L,W,A,mode)
        coeff=None
        co=[];pp=[];mu=[];orders=[]
        for t,u in enumerate(test):
            k=ix[u]
            coeff,p,means,valid,err=train(X[:u+1],k,ix[:u+1],o[:k],coeff)
            co.append(coeff);pp.append(p);mu.append(means)
            orders.append(np.lexsort((names,-(p@means))))
            logs.append(dict(model=mode,decision=dates[k],known=dates[k-1],last_end=dates[valid[-1]+21],
                        months=len(valid),dim=X.shape[2],gradient=err))
            if t%10==0:print(mode,t,dates[k].date(),flush=True)
        np.savez(tmp/(mode+'.npz'),coef=co,prob=pp,means=mu,rank=orders)
        save(logs,'tempi')
        print('OK',mode,len(logs),flush=True)
if __name__=='__main__':run()
