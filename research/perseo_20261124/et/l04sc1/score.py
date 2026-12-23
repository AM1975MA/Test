import os
for k in ['OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS']:os.environ[k]='1'
import numpy as np,pandas as pd,subprocess
from scipy.stats import rankdata
from forecast import prices,matured
subprocess.run("sha256sum --quiet -c sc/locked.sha256".split(),check=True)
def rate(a,b):
 with np.errstate(divide='ignore',invalid='ignore'):return np.asarray(a)*100/b
def metrics(c):
 p=rate(c[...,0],c[...,1]);n=rate(c[...,2],c[...,3]);return (p+n)/2,p,n
def counts(ix,col):
 a=up[ix];t=T[ix];f=F[ix];z=Z[ix][:,col]
 k=t*(F.max()+1)+f;w=1/np.bincount(k)[k];w/=np.bincount(t,w)[t]
 def agg(b):return np.bincount(t,w*b,minlength=34)
 pos=agg(a)[:,None];neg=agg(~a)[:,None]
 tp=np.stack([agg(a&v) for v in z.T],axis=1);tn=np.stack([agg(~a&~v) for v in z.T],axis=1)
 return np.stack(np.broadcast_arrays(tp,pos,tn,neg),axis=-1)
def auc(ix):
 u=[]
 for j in range(34):
    ii=ix[T[ix]==j];n=up[ii].sum()
    if not n or n==len(ii):continue
    ranks=rankdata(scores[ii],axis=0)
    u.append((ranks[up[ii]].sum(0)-n*(n+1)/2)/n/(len(ii)-n))
 return (np.mean(u,axis=0)*100 if u else np.full(K,np.nan)),len(u)
def compare(c):
 b=metrics(c)[0];return b[...,3:]-b[...,0:1]
def boot(c):
 rng=np.random.default_rng(230126);obs=compare(c.sum(0))
 drops=np.array([compare(c[np.arange(34)//12!=h].sum(0)) for h in range(3)])
 single=np.array([compare(c.sum(0)-row) for row in c])
 for L in (3,6):
    starts=rng.integers(0,34,size=(20000,(34+L-1)//L))
    ix=((starts[:,:,None]+np.arange(L))%34).reshape(20000,-1)[:,:34]
    mult=np.zeros((len(ix),34));np.add.at(mult,(np.arange(len(ix))[:,None],ix),1)
    dif=compare((mult@c.reshape(34,-1)).reshape(-1,K,4))
    assert np.isfinite(dif).all()
    lo,hi=np.quantile(dif,[.0025,.9975],axis=0)
    for k,name in enumerate(labels[3:]):
        bands.append([name,L,obs[k],lo[k],hi[k],*drops[:,k],single[:,k].min(),single[:,k].max()])
def allstats(sel,g):
 ix=np.flatnonzero(sel&ext);full=counts(ix,range(K))
 if m=='TR' and g=='A2_dec':boot(full)
 a,n=auc(ix);ba,p,r=metrics(full.sum(0));raw=(Z[ix]==up[ix,None]).mean(0)*100
 other=metrics(counts(np.flatnonzero(sel&nz),range(K)).sum(0))[0]
 ii=ix[(prev[ix]>=0)&(sel&ext)[prev[ix]]];rev=up[ii]!=up[prev[ii]];chg=Z[ii]!=Z[prev[ii]];hit=chg&(Z[ii]==up[ii,None])
 for k,name in enumerate(labels):
    base=[m,g,name]
    summary.append(base+[sel.sum(),(sel&ok).sum(),len(ix),up[ix].sum(),len(ix)-up[ix].sum(),ba[k],ba[k]-ba[0],p[k],r[k],raw[k],a[k],n,other[k],(~rev).sum(),chg[~rev,k].sum(),rev.sum(),chg[rev,k].sum(),hit[rev,k].sum(),(Z[ix,k]&up[ix]).sum(),(~Z[ix,k]&~up[ix]).sum()])
    for h in range(3):
        q=full[np.arange(34)//12==h].sum(0);b,u,d=metrics(q)
        annual.append(base+[2024+h,b[k],b[k]-b[0],u[k],d[k]])
    for t,date in enumerate(dates):monthly.append(base+[date,*full[t,k]])
    if k<3:continue
    choose=[]
    for j in range(34):
        selj=np.flatnonzero(sel&(T==j));order=np.argsort(-abs(scores[selj,k]),kind='stable')
        choose.extend(selj[order[:(len(selj)+1)//2]])
    ch=np.array(choose,dtype=int);ch=ch[ext[ch]];b,u,d=metrics(counts(ch,[0,k]).sum(0))
    abstain.append(base+[len(choose),sel.sum(),len(ch),len(ix),len(np.unique(T[ch])),b[1],b[0],b[1]-b[0],u[1],d[1]])
def write(rows,cols,f):
 a=pd.DataFrame(rows,columns=cols.split());a.to_csv(f+'.csv',index=False,float_format='%.10g');return a
summary=[];annual=[];bands=[];abstain=[];individual=[];monthly=[]
ids=[100*k+j for k in range(3) for j in range(71,101)]
for m in ['TR','EU','USA']:
 ref=np.load('priv2/'+m+'.npz');x=ref['X'];T=x[:,-1].astype(int);F=x[:,2].astype(int);bits=ref['bits'];dates=ref['dates']
 s=np.load('privsc/'+m+'.npz');scores=s['scores'];labels=s['labels'];Z=scores>=0;K=len(labels)
 assert np.array_equal(s['keys'],x[:,[1,-1]]) and K==13
 prev=np.load('priv4/'+m+'.npz')['prev'];y=np.load('priv3/y'+m+'.npy')
 cal,names,o,c,v=prices(m);et=np.load('et172/'+m+'20.npy',mmap_mode='r')
 check=[];count=0
 for j,dt in enumerate(dates):
    day=cal.get_loc(dt);k=x[T==j,1].astype(int)
    a=et[count:count+len(k)];assert (a[:,1]==day).all() and np.array_equal(a[:,2],k)
    count+=len(k)*int((et[:,0]==24+j).sum()//len(k))
    target=matured(o,c,v,day,k,len(c))
    np.testing.assert_allclose(target,np.expm1(a[:,8]),rtol=0,atol=2e-12,equal_nan=True)
    check.extend(target)
 np.testing.assert_allclose(y,np.array(check),rtol=0,atol=2e-12,equal_nan=True)
 ok=np.isfinite(y);ext=ok&(abs(y)>=.03);nz=ok&(y!=0);up=y>0
 for g in ['A2_dec','cat','O_dec','O_10','F7']:
    flags=(bits&(1<<list(ref['groups']).index(g)))!=0
    allstats(flags[90],g)
    for bid,sel in zip(ids,flags[:90]):
        ix=np.flatnonzero(sel&ext)
        b,u,d=metrics(counts(ix,range(K)).sum(0))
        for k,name in enumerate(labels):individual.append([m,g,name,bid,len(ix),b[k],b[k]-b[0],u[k],d[k]])
 print(m,len(x),'ok',flush=True)
df=write(summary,'m g model n valid extreme pos neg BA delta up down raw AUC datesAUC BA_nonzero stable false_switch reversals detected exact tp tn','sc/summary')
write(annual,'m g model year BA delta up down','sc/annual')
write(monthly,'m g model date wtp wp wtn wn','sc/monthly')
write(abstain,'m g model selected total extreme ext_total months BA pairedS delta up down','sc/abstain')
w=write(bands,'model block delta lo hi omit24 omit25 omit26 min_drop1 max_drop1','sc/bands')
a=write(individual,'m g model basket n_ext BA delta up down','privsc/baskets')
b=a.groupby(['m','g','model'],sort=False).agg(BA=('BA','median'),delta=('delta','median'),available=('delta','count'),better=('delta',lambda x:(x>1e-10).sum()),worse=('delta',lambda x:(x< -1e-10).sum())).reset_index()
b.to_csv('sc/baskets.csv',index=False,float_format='%.10g')
tr=df.query("m=='TR' and g=='A2_dec'").set_index('model')
crit=tr.iloc[3:][['BA','delta','up','down']].copy();crit['gain3']=crit.delta>=3
crit['recall']=(crit.up>=tr.loc['S','up']-2)&(crit.down>=tr.loc['S','down']-2)
crit['bands']=w.groupby('model').lo.min()>0
crit['omit']=w.groupby('model')[['omit24','omit25','omit26']].min().min(axis=1)>0
crit['median']=b.query("m=='TR' and g=='A2_dec'").set_index('model').delta>0
crit['pass']=crit.iloc[:,4:].all(axis=1);crit.to_csv('sc/criteria.csv',float_format='%.10g')
print(tr[['BA','delta','up','down','AUC','BA_nonzero','false_switch','detected','exact']].round(2).to_string())
