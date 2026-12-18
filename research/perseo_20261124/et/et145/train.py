import pandas as pd,numpy as np,hashlib,warnings
from sklearn.linear_model import LogisticRegression
from sklearn.exceptions import ConvergenceWarning
warnings.simplefilter('error',ConvergenceWarning)
base='P sign p down pvol vrank'.split()
groups=dict(VS=['V','S'],VU=['V','U'],Acc=['acc'],Jerk=['jerk'],Phase=['sin','cos','turn','persist'],Oct=['o'+str(i) for i in range(1,9)]+['step'])
features=list(dict.fromkeys(base+sum(groups.values(),[])))
def pairs(g,lim=.05):
    i=np.flatnonzero(g.up);j=np.flatnonzero(g.dn)
    q=g.q.to_numpy()
    a,b=np.where(abs(q[i,None]-q[j])<=lim)
    return i[a],j[b]
def log(x,y,w,b,inter=True):
    model=LogisticRegression(C=.25,fit_intercept=inter,max_iter=600,tol=1e-10)
    return model.fit(x,y,sample_weight=w).decision_function(b)
def train(h,v):
    w=10/h.groupby('date').row.transform('size').values;n=len(h)
    a=pd.concat([h,v])
    def std(x):
        mu=np.average(x[:n],axis=0,weights=w)
        sd=np.sqrt(np.average((x[:n]-mu)**2,axis=0,weights=w))
        return (x-mu)/np.where(sd<1e-9,1,sd)
    raw=a[features+['lv']].to_numpy(float)
    mu=np.divide(np.nansum(raw[:n]*w[:,None],axis=0),np.maximum(1e-12,w@np.isfinite(raw[:n])))
    allx=std(np.where(np.isfinite(raw),raw,mu))
    x=allx[:,:-1];l=allx[:,-1];H=np.c_[np.ones(len(l)),l,l*l]
    sw=np.sqrt(w[:,None])
    r=x-H@np.linalg.lstsq(H[:n]*sw,x[:n]*sw,rcond=None)[0]
    err=np.max(abs((H[:n].T*w)@r[:n]))/w.sum()
    assert err<1e-8
    Z=np.clip(std(r),-3,3);T=np.clip(x,-3,3)
    y=h.up.values.astype(int)
    out={}
    for k,cols in dict(Raw=[],Res=[],**groups,Full=features[len(base):]).items():
        b=(T if k=='Raw' else Z)[:,[features.index(c) for c in base+cols]]
        out[k]=log(b[:n],y,w,b[n:])
    ij=[];weights=[]
    for _,g in h.groupby('date'):
        i,j=pairs(g)
        if len(i):
            ij.append(np.array([g.index.values[i],g.index.values[j]]))
            weights.extend([5/len(i)]*len(i))
    for k,L in [('Dbase',len(base)),('D',len(features))]:
        if not ij:out[k]=np.zeros(len(v));continue
        i,j=np.hstack(ij)
        delta=Z[i,:L]-Z[j,:L]
        out[k]=log(np.r_[delta,-delta],np.repeat([1,0],len(i)),np.tile(weights,2),Z[n:,:L],False)
    return out,err,len(weights),len(ij)
def load():
    f=pd.read_pickle('et145/cache.pkl')
    b=pd.read_csv('et144/pred.csv.gz',float_precision='round_trip').set_index('row')
    f['B144']=b.B.reindex(f.index)
    return f
if __name__=='__main__':
    f=load();out=[];lock=[]
    for m,a in f.groupby('market'):
        for d,v in a[a.date>='2024'].groupby('date'):
            h=a[a.valid&a['tail']&(a.end<d)&(a.date<d)].reset_index(drop=True)
            z,err,npair,months=train(h,v)
            p=v[['row','market','date','rankR','oct','prev','step','octz','prevz','stepz']].assign(**z)
            assert np.isfinite(p[list(z)]).all().all() and h.end.max()<d
            out.append(p)
            lock.append([m,d,len(v),len(h),h.end.max(),npair,months,err,hashlib.sha256(p.to_csv(index=False).encode()).hexdigest()])
    pd.concat(out).to_csv('et145/pred.csv.gz',index=False,compression={'method':'gzip','mtime':0})
    pd.DataFrame(lock,columns='m date N train last_end pairs pair_months orth_error sha256'.split()).to_csv('et145/lock.csv',index=False)
