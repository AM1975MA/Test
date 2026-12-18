import sys,hashlib
sys.path.insert(0,'et145')
from train import np,pd,features,base,pairs
from scipy.optimize import minimize
from scipy.special import expit
from concurrent.futures import ProcessPoolExecutor
geom=['omega','alpha','curve','radial']
octs=['o'+str(i) for i in range(1,9)]+['step']
groups=dict(Base=base,Motion=['V','S','U'],Deriv=['acc','jerk'],Phase=['sin','cos','turn','persist'],States=octs)
trans=['t%d%d'%(j,k) for j in range(1,9) for k in range(1,9)]
add=dict(AllGeom=geom,Trans=trans,State4=['in4','stay4','out4'],State8=['in8','stay8','out8'],**{k:[k] for k in geom})
drop={**groups,**{k:[k] for k in features}}
names=features+geom+trans+add['State4']+add['State8']
def get():
    f=pd.read_pickle('et146/cache.pkl')
    f['top']=(f.rankR<=20).astype(int)
    f['high']=(f.q>f.groupby(['market','date']).q.transform('median')).astype(int)
    t=f.prev*10+f.oct
    b={k:(t==int(k[1:])).astype(float) for k in trans}
    for k in [4,8]:
        b['in'+str(k)]=((f.prev>0)&(f.prev!=k)&(f.oct==k)).astype(float)
        b['out'+str(k)]=((f.prev==k)&(f.oct>0)&(f.oct!=k)).astype(float)
        b['stay'+str(k)]=(t==11*k).astype(float)
    return f.join(pd.DataFrame(b))
def solve(Z,i,j,w):
    if not len(i):return np.zeros(Z.shape[1])
    N=len(Z)
    def cost(b):
        a=Z@b;d=a[j]-a[i];s=w*expit(d)
        grad=Z.T@(np.bincount(j,s,minlength=N)-np.bincount(i,s,minlength=N))
        return w@np.logaddexp(0,d)+2*(b@b),grad+4*b
    r=minimize(cost,np.zeros(Z.shape[1]),jac=True,method='L-BFGS-B',options=dict(ftol=1e-14,gtol=1e-9,maxiter=500))
    assert np.max(abs(r.jac))<.001
    return r.x
def transform(raw,n,w):
    mu=np.nansum(raw[:n]*w[:,None],axis=0)/np.maximum(1e-12,w@np.isfinite(raw[:n]))
    def std(x):
        m=np.average(x[:n],axis=0,weights=w)
        s=np.sqrt(np.average((x[:n]-m)**2,axis=0,weights=w))
        return (x-m)/np.where(s<1e-9,1,s)
    z=std(np.where(np.isfinite(raw),raw,mu));x=z[:,:-1];l=z[:,-1]
    H=np.c_[np.ones(len(l)),l,l*l];sw=np.sqrt(w[:,None])
    return np.clip(std(x-H@np.linalg.lstsq(H[:n]*sw,x[:n]*sw,rcond=None)[0]),-3,3)
def one(key):
    m,d=key
    a=F[F.market==m];h=a[a.valid&a['tail']&(a.end<d)&(a.date<d)].reset_index(drop=True);v=a[a.date==d]
    n=len(h);raw=pd.concat([h,v])[names+['lv']].values.astype(float)
    dt=pd.factorize(h.date)[0]
    def weight(x):return 10/np.bincount(x)[x]
    Z=transform(raw,n,weight(dt))
    i,j=np.hstack([np.array([g.index.values[x] for x in pairs(g)]) for _,g in h.groupby('date')])
    w=weight(dt[i])
    def fit(cols,idx=None):
        b=Z[:,[names.index(c) for c in cols]]
        l,r=(i,j) if idx is None else (i[idx],j[idx])
        return b[n:]@solve(b[:n],l,r,weight(dt[l]))
    b=v[['row','market','date','rankR','top','high']].copy()
    b['D']=fit(features)
    for k,cs in drop.items():b['omit_'+k]=fit([c for c in features if c not in cs])
    for k,cs in add.items():b[k]=fit(features+cs)
    counts=[]
    for c in ['top','high']:
        x=h[c].values;pred=b.D.values.copy()
        for u in [0,1]:
            sel=(x[i]==u)&(x[j]==u);counts.append(sel.sum())
            if sel.any():
                mask=v[c].values==u
                pred[mask]=fit(features,sel)[mask]
        b['spec_'+c]=pred
    extra=[]
    if m=='USA':
        fam=h.family_id.values;test=v.family_id.values
        for u in np.unique(a.family_id):
            keep=fam!=u;ok=keep[i]&keep[j]
            remap=np.cumsum(keep)-1
            X=transform(raw[np.r_[keep,np.ones(len(v),bool)]][:,list(range(len(features)))+[-1]],keep.sum(),weight(dt[keep]))
            beta=solve(X[:keep.sum()],remap[i[ok]],remap[j[ok]],weight(dt[i[ok]]))
            mask=(test!=u)&(v.top.values==1)
            extra.extend(zip(v.row.values[mask],[u]*mask.sum(),X[keep.sum():][mask]@beta))
    assert h.end.max()<d and b.notna().all().all()
    return b,extra,[m,d,len(v),len(h),h.end.max(),len(i),*counts,hashlib.sha256(b.to_csv(index=False).encode()).hexdigest()]
if __name__=='__main__':
    import multiprocessing as mp
    F=get()
    keys=list(F[F.date>='2024'].groupby(['market','date']).groups)
    with ProcessPoolExecutor(5,mp_context=mp.get_context('fork')) as pool:out=list(pool.map(one,keys))
    pred=pd.concat([x[0] for x in out])
    ref=pd.read_csv('et145/pred.csv.gz',float_precision='round_trip').set_index('row')
    err=abs(ref.D-pred.set_index('row').D).max()
    print('D max abs logit difference',err)
    assert err<.001
    pd.DataFrame([x[2] for x in out],columns='m date N train last_end pairs outside inside low high sha256'.split()).to_csv('et146/lock.csv',index=False)
    for k,x in [('pred',pred),('refit',pd.DataFrame(sum([x[1] for x in out],[]),columns=['row','excluded','value']))]:
        x.to_csv('et146/'+k+'.csv.gz',index=False,compression={'method':'gzip','mtime':0})
