"""Exploratory SC1c. Same scoring population for paired comparisons."""
import numpy as np,pandas as pd,subprocess
subprocess.run("sha256sum --quiet -c sc/locked.sha256".split(),check=True)
def calls(ii):
 S,R,O=A[ii][:,[0,1,5]].T
 high=np.zeros(len(ii),bool);top=high.copy();quota=high.copy()
 for t in np.unique(T[ii]):
    j=np.flatnonzero(T[ii]==t);order=j[np.argsort(-abs(O[j]),kind='stable')]
    high[order[:(len(j)+1)//2]]=True;top[order[:(len(j)+3)//4]]=True
    k=(O[j]>=0).sum();quota[j[np.argsort(-R[j],kind='stable')[:k]]]=True
    assert quota[j].sum()==k
 agree=(O>=0)==(R>=0)
 pred=np.column_stack([R>=0,O>=0,S>=0,np.where(high,O,R)>=0,np.where(high,O,S)>=0,quota])
 return pred,high,top,agree
def stats(i,z):
 e=np.isfinite(Y[i])&(abs(Y[i])>=.03);pos=Y[i[e]]>0;t=T[i[e]];f=F[i[e]];z=z[e]
 key=t*(F.max()+1)+f;w=1/np.bincount(key)[key];w/=np.bincount(t,w)[t]
 def agg(x):return np.bincount(t,w*x,minlength=34)
 q=np.stack([np.column_stack([agg(p&pos),agg(pos),agg(~p&~pos),agg(~pos)]) for p in z.T],axis=1)
 return q,e.sum(),len(np.unique(t))
def rates(c):
 with np.errstate(divide='ignore',invalid='ignore'):
    u=100*c[...,0]/c[...,1];d=100*c[...,2]/c[...,3]
 return (u+d)/2,u,d
def bands(c,which,scope):
 def delta(x):
    b=rates(x)[0];return b[...,which]-b[...,[0]]
 drops=np.array([delta(c[np.arange(34)//12!=j].sum(0)) for j in range(3)])
 rng=np.random.default_rng(230128)
 for L in (3,6):
    starts=rng.integers(0,34,size=(20000,(34+L-1)//L))
    ix=((starts[:,:,None]+np.arange(L))%34).reshape(20000,-1)[:,:34]
    mult=np.zeros((len(ix),34));np.add.at(mult,(np.arange(len(ix))[:,None],ix),1)
    draws=delta((mult@c.reshape(34,-1)).reshape(-1,c.shape[1],4))
    assert np.isfinite(draws).all()
    lo,hi=np.quantile(draws,[.025/4,1-.025/4],axis=0)
    for k,j in enumerate(which):limits.append([scope,names[j],L,delta(c.sum(0))[k],lo[k],hi[k],*drops[:,k]])
names=['R','O','S','OR','OS','quotaR'];out=[];limits=[];yr=[]
for m in ['TR','EU','USA']:
 ref=np.load('priv2/'+m+'.npz');x=ref['X'];T=x[:,-1].astype(int);F=x[:,2].astype(int);bits=ref['bits']
 a=np.load('privsc/'+m+'.npz');A=a['scores'];assert a['labels'][[0,1,5]].tolist()==['S','R','O']
 Y=np.load('priv3/y'+m+'.npy')
 for g in ['cat','A2_dec','O_dec','O_10','F7']:
    flags=(bits&(1<<list(ref['groups']).index(g)))!=0
    for bid,sel in zip([100*k+j for k in range(3) for j in range(71,101)]+[0],flags):
        i=np.flatnonzero(sel);z,h,q,agree=calls(i)
        for tag,k in [('full',np.ones(len(i),bool)),('half',h),('quarter',q),('agree',agree)]:
            v=z if tag=='full' else z[:,:3]
            c,e,n=stats(i[k],v[k]);b,p,d=rates(c.sum(0))
            if m=='TR' and g=='cat' and not bid and tag in ['full','half']:bands(c,[3,4,5] if tag=='full' else [1],tag)
            for j in range(len(b)):
                out.append([m,g,bid,tag,names[j],len(i),k.sum(),e,n,b[j],p[j],d[j],b[j]-b[0],b[j]-b[1],b[j]-b[2]])
                if not bid:
                    for year in range(3):
                        ba=rates(c[np.arange(34)//12==year].sum(0))[0]
                        yr.append([m,g,tag,names[j],2024+year,ba[j],ba[j]-ba[0]])
def save(x,f):x.to_csv(f+'.csv',index=False,float_format='%.10g')
a=pd.DataFrame(out,columns='m g basket scope model total n extreme months BA up down dR dO dS'.split())
save(a[a.basket==0],'sc/cover');save(a[a.basket!=0],'privsc/cover_baskets')
save(a[a.basket!=0].groupby(['m','g','scope','model']).agg(BA=('BA','median'),deltaR=('dR','median'),available=('dR','count'),betterR=('dR',lambda z:(z>1e-10).sum()),worseR=('dR',lambda z:(z< -1e-10).sum())).reset_index(),'sc/cover_baskets')
save(pd.DataFrame(limits,columns='scope model block delta lo hi omit24 omit25 omit26'.split()),'sc/cover_bands')
save(pd.DataFrame(yr,columns='m g scope model year BA dR'.split()),'sc/cover_years')
print(a.query("basket==0 and m=='TR' and g=='cat'").round(2).to_string(index=False))
