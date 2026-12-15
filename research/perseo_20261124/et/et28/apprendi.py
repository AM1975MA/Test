from testk import *
def pred(Y,X,i):
    # no access to the prior month return or to any future observation
    x=X[:,:i-1,:].reshape(-1,X.shape[-1]);y=Y[:,:i-1,:].reshape(-1,10)
    mu=x.mean(0);sd=x.std(0)
    z=(x-mu)/sd
    beta=np.linalg.solve(z.T@z+len(x)*np.eye(z.shape[1]),z.T@(y-y.mean(0)))
    return (X[:,i]-mu)/sd@beta+y.mean(0),y.mean(0)
def learn():
    data=pd.read_csv(O/'fissi_log.csv')
    raw=np.array([data.loc[(~data.flat)&(data.market==m),dates].values.T for m in M])
    assert raw.shape==(3,58,10)
    Y=raw-raw[:,:,1:2];X=np.stack([setup(m).x for m in M]);assert np.isfinite(X).all()
    ks=np.full((3,58),2)
    methods={r:ks.copy() for r in ['E14','Ridge','Media','Varianza','Uno','Tre','Cinque','Dieci']}
    for r,k in [('Uno',1),('Tre',3),('Cinque',5),('Dieci',10)]:methods[r][:,24:]=k
    rows=[]
    for j,m in enumerate(M):
        methods['Varianza'][j,24:]=variance(setup(m))[24:]
    for i in range(24,58):
        pr,base=pred(Y,X,i)
        methods['Ridge'][:,i]=pr.argmax(axis=1)+1;methods['Media'][:,i]=base.argmax()+1
        np.testing.assert_array_equal(pred(Y[:,:i-1],X[:,:i+1],i)[0],pr)
        for j,m in enumerate(M):
            for k in range(10):
                rows.append(dict(market=m,month=dates[i],last=dates[i-2],k=k+1,prediction=pr[j,k],baseline=base[k],actual=Y[j,i,k],
                   selected=methods['Ridge'][j,i]==k+1))
    write(rows,'previsioni')
    return methods
def dyn(job):
    m,r,ks,sc,shift,cl=job;c=setup(m)
    ks=ks.copy();ks[24:]=np.roll(ks[24:],shift)
    x,details=trial(c,ks,sc,exclude=cl)
    a=pd.DataFrame(details).drop_duplicates('mi').iloc[24:]
    tag=dict(market=m,rule=r,scenario=sc,shift=shift,cluster=cl)
    return dict(**tag,**stats(x,2024),meanK=a.n.mean(),minK=a.n.min(),maxK=a.n.max(),one=(a.n==1).sum(),two=(a.n==2).sum(),above=(a.n>2).sum(),corr_eff=a.cor_eff.mean()),[
        dict(**tag,month=dates[i],k=ks[i],logret=v) for i,v in enumerate(monthly(x)) if i>=24]
def boot(A,bs,seed=20261215):
    n=len(A)
    rng=np.random.default_rng(seed)
    inds=(rng.integers(n,size=(12000,(n+bs-1)//bs,1))+np.arange(bs))%n
    vals=A[inds.reshape(12000,-1)[:,:n]].mean(axis=1)
    sd=vals.std(0,ddof=1);est=A.mean(0)
    q=np.quantile((abs(vals-est)/np.maximum(sd,1e-14)).max(1),.95)
    return np.array([est,est-q*sd,est+q*sd]).T
def intervals(logs):
    z=pd.DataFrame(logs)
    u=z.query("shift==0 and scenario=='base' and not cluster").pivot(index='month',columns=['market','rule'],values='logret')
    rows=[]
    for group,refs in [('primaria',[('Ridge','E14'),('Ridge','Media')]),('secondaria',[('Varianza','E14'),('Uno','E14'),('Media','E14'),('Tre','E14')])]:
        a=np.array([u[m,r]-u[m,h] for m in M for r,h in refs]).T
        for b in [3,6,12]:
            for (m,(r,h)),val,monthly in zip(product(M,refs),boot(a*12,b),a.T):
                rows.append(dict(family=group,rule=r,ref=h,market=m,b=b,annual_log=val[0],lo=val[1],hi=val[2],trim3=np.sort(monthly)[:-3].sum(),wins=(monthly>1e-10).sum()))
    write(rows,'intervalli')
    q=pd.read_csv(O/'previsioni.csv').query('k!=2')
    q['model']=(q.prediction-q.actual)**2;q['mean']=(q.baseline-q.actual)**2
    v=q.groupby(['market','month'])[['mean','model']].mean()
    a=np.stack([(v.loc[m,'mean']-v.loc[m,'model'])/v.loc[m,'mean'].mean() for m in M],axis=1)
    write([dict(market=m,skill=est,lo=lo,hi=hi) for m,(est,lo,hi) in zip(M,boot(a,6))],'errore')
def main():
    methods=learn()
    todo=[(m,r,z[j],sc,0,False) for j,m in enumerate(M) for r,z in methods.items() for sc in SC]
    todo.extend((m,r,methods[r][j],'base',0,True) for j,m in enumerate(M) for r in ['Ridge','Varianza','Tre','Cinque','Dieci'])
    control=[(m,r,methods[r][j],'base',shift,False) for j,m in enumerate(M) for r in ['Ridge','Varianza'] for shift in range(1,34)]
    with ProcessPoolExecutor(6) as pool:
        a=list(pool.map(dyn,todo,chunksize=4))
        write([z[0] for z in a],'adattive')
        logs=sum([z[1] for z in a],[])
        write(logs,'mesi');intervals(logs)
        print('principali',len(a),flush=True)
        a=list(pool.map(dyn,control,chunksize=6))
        write([z[0] for z in a],'rotazioni')
if __name__=='__main__':main()
