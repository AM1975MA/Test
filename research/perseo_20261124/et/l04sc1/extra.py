"""L04SC1b. Allocate a fixed number of positives before evaluating."""
import numpy as np,pandas as pd,os,subprocess
from pathlib import Path
subprocess.run("sha256sum --quiet -c sc/locked.sha256".split(),check=True)
def assign(S,rows):
 # shapes restricted to the selection, in chronological order
 t=T[rows];N=len(rows);out=np.zeros((N,3),bool);keep=np.zeros((N,2),bool)
 for j in np.unique(t):
    ix=np.flatnonzero(t==j);c=rows[ix];z=S[c,0]>=0;k=z.sum()
    order=np.argsort(-abs(S[c,0]),kind='stable')
    for l,q in enumerate([2,4]):keep[ix[order[:(len(ix)+q-1)//q]],l]=True
    for l,col in enumerate([12,7]):out[ix[np.argsort(-S[c,col],kind='stable')[:k]],l]=True
    out[ix,2]=z
    weak=order[(len(ix)+1)//2:];num=z[weak].sum()
    out[ix[weak],2]=False
    out[ix[weak[np.argsort(-S[c[weak],12],kind='stable')[:num]]],2]=True
    assert (out[ix].sum(0)==k).all()
 return out,keep
def calc(rows,Z,ref):
    idx=ext[rows];sel=rows[idx];t=T[sel];f=F[sel];truth=y[sel]>0
    key=t*(F.max()+1)+f;w=1/np.bincount(key)[key];w/=np.bincount(t,w)[t]
    good=Z[idx]==truth[:,None];old=ref[idx]==truth
    def sums(x):return np.bincount(t,w*x,minlength=34)
    c=np.stack([np.column_stack([sums(g&truth),sums(truth),sums(g&~truth),sums(~truth)]) for g in good.T],axis=1)
    return c,np.asarray([(~old[:,None]&good).sum(0),(old[:,None]&~good).sum(0),(Z!=ref[:,None]).sum(0)]).T
def metrics(c):
    with np.errstate(divide='ignore',invalid='ignore'):
        p=c[...,0]/c[...,1]*100;n=c[...,2]/c[...,3]*100
    return (p+n)/2,p,n
def band(c,cols,base):
    def delta(x):
        b=metrics(x)[0];return b[...,cols]-b[...,[base]]
    drops=np.array([delta(c[np.arange(34)//12!=j].sum(0)) for j in range(3)])
    rng=np.random.default_rng(230127)
    for L in (3,6):
        starts=rng.integers(0,34,size=(20000,(34+L-1)//L))
        ix=((starts[:,:,None]+np.arange(L))%34).reshape(20000,-1)[:,:34]
        count=np.zeros((len(ix),34));np.add.at(count,(np.arange(len(ix))[:,None],ix),1)
        draws=delta((count@c.reshape(34,-1)).reshape(-1,len(names),4))
        assert np.isfinite(draws).all()
        lo,hi=np.quantile(draws,[.025/4,1-.025/4],axis=0)
        for k,col in enumerate(cols):bands.append([g,names[col],names[base],L,delta(c.sum(0))[k],lo[k],hi[k],*drops[:,k]])
names=['S','quotaMix','quotaP','weakMix','R','O','Conf']
ids=[100*k+j for k in range(3) for j in range(71,101)]+[0]
rowsout=[];bands=[];abst=[]
for m in ['TR','EU','USA']:
 ref=np.load('priv2/'+m+'.npz');x=ref['X'];T=x[:,-1].astype(int);F=x[:,2].astype(int);bits=ref['bits']
 s=np.load('privsc/'+m+'.npz');scores=s['scores'];assert s['labels'][[0,1,2,5,7,12]].tolist()==['S','R','Conf','O','P','SMix']
 y=np.load('priv3/y'+m+'.npy');ext=np.isfinite(y)&(np.abs(y)>=.03)
 for g in ['A2_dec','cat','O_dec','O_10','F7']:
    flags=(bits&(1<<list(ref['groups']).index(g)))!=0
    for bid,sel in zip(ids,flags):
        rows=np.flatnonzero(sel);q,keep=assign(scores,rows);S=scores[rows,0]>=0
        z=np.column_stack([S,q,scores[rows][:,[1,5,2]]>=0])
        c,counts=calc(rows,z,S)
        counts[5]=calc(rows,z[:,5:6],z[:,4])[1][0]
        b,p,n=metrics(c.sum(0))
        for k,name in enumerate(names):
            base=4 if k==5 else 0
            rowsout.append([m,g,bid,name,names[base],len(rows),ext[rows].sum(),b[k],b[k]-b[base],p[k],n[k],*counts[k]])
        if bid:continue
        if m=='TR' and g=='A2_dec':band(c,[1,2,3],0)
        if m=='TR' and g=='cat':band(c,[5],4)
        for tag,h in zip([50,25],keep.T):
            u=rows[h];a=calc(u,z[h][:,[0,6]],S[h])[0]
            bs,ps,ns=metrics(a.sum(0))
            abst.append([m,g,tag,len(u),len(rows),ext[u].sum(),ext[rows].sum(),len(np.unique(T[u[ext[u]]])),bs[0],ps[0],ns[0],bs[1]])
def write(df,f):df.to_csv(f+'.csv',index=False,float_format='%.10g')
a=pd.DataFrame(rowsout,columns='m g basket model base n extreme BA delta up down fixed lost changed'.split())
write(a[a.basket==0],'sc/extra')
write(a[a.basket!=0],'privsc/extra_baskets')
write(a[a.basket!=0].groupby(['m','g','model','base']).agg(BA=('BA','median'),delta=('delta','median'),available=('delta','count'),better=('delta',lambda x:(x>1e-10).sum()),worse=('delta',lambda x:(x< -1e-10).sum())).reset_index(),'sc/extra_baskets')
write(pd.DataFrame(abst,columns='m g fraction n full extreme full_ext dates S up down Conf'.split()),'sc/select')
write(pd.DataFrame(bands,columns='g model base block delta lo hi omit24 omit25 omit26'.split()),'sc/extra_bands')
print(a.query("basket==0 and m=='TR' and g=='A2_dec'").round(2).to_string(index=False))
