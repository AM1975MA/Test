from riscontro import *
tests=[('QUALITA_BP','diretta','QUALITA','BP'),('QUALITA_SOLO_E','diretta','QUALITA','SOLO_E'),('RELATIVA_BP','diretta','RELATIVA','BP'),('SOLO_E_BP','diretta','SOLO_E','BP'),('LIBERA_BP','diretta','LIBERA','BP')]
for k,(a,b) in confronti.items():
    tests+= [(k,'fissa',a,b),(k,'trasferita',k+'_T',k+'_0'),(k,'ritarata',k+'_1',k+'_0')]
draw=np.random.default_rng(20261234).integers(0,82,(4999,14))
def single(m):
    allv=[]
    for g in groups:
        v,t,mo,d=read(40,m,g);allv.append(v[:61])
    v=np.stack(allv,1)
    idx=np.array([[list(t).index(k) for k in row[2:]] for row in tests])
    yr=(pd.Timestamp(d[-1])-pd.Timestamp(d[0])).days/365.2425
    def effects(p):
        diff=p[:,idx[:,0]]-p[:,idx[:,1]]
        return np.stack((diff[:,:,0],np.median(diff[:,:,1:],axis=2)),axis=2)
    truth=metric(v,pd.DatetimeIndex(d))[:,:,2:]
    baseline=effects(truth[None])[0]
    flat=v.reshape(-1,v.shape[-1])
    blocks=np.stack([pieces(flat[:,a:b+1]) for a,b in zip(mo,mo[1:])])
    b=blocks.copy()
    for j in range(1,6):
        b=combine(b,np.roll(blocks,-j,0))
        if j==3:b4=b.copy()
    bootstrap=[]
    for i in range(0,len(draw),16):
        ix=draw[i:i+16]
        full=b[ix[:,0]]
        for k in range(1,13):full=combine(full,b[ix[:,k]])
        est=ratios(combine(full,b4[ix[:,13]]),yr).reshape(len(ix),61,31,2)
        if i==0:
            s=((ix[0,:,None]+np.arange(6))%82).ravel()[:82]
            day=np.concatenate([np.arange(mo[j],mo[j+1]) for j in s])
            growth=flat[:,1:]/flat[:,:-1]
            path=np.c_[np.ones(len(flat)),np.cumprod(growth[:,day],axis=1)]
            check=metric(path,pd.DatetimeIndex(d))[:,2:]
            compare(check,est[0].reshape(-1,2))
        bootstrap.append(effects(est))
    return baseline,np.concatenate(bootstrap)
if __name__=='__main__':
    A=[];B=[]
    for m in areas:
        x,y=single(m)
        print(m,x[0],flush=True);A.append(x);B.append(y)
    A=np.stack(A);B=np.stack(B,1)
    se=B.std(0,ddof=1)
    z=np.abs(B-A)/np.where(se>1e-10,se,np.inf)
    crit=np.quantile(z.max(axis=(1,2,3,4)),.95,method='higher')
    print(crit)
    result=[]
    for ix in np.ndindex(A.shape):
        i,j,k,l=ix;delta=A[ix];h=se[ix]*crit
        result.append([areas[i],*tests[j],['catalogo','mediana'][k],['Calmar','Sortino'][l],delta,se[ix],crit,delta-h,delta+h])
    save(result,'bande','area domanda modo nuovo base serie metrica delta errore critico inf sup')
