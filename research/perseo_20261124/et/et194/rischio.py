"""Blocchi circolari. Drawdown calcolato anche dentro ogni mese e fra mesi concatenati."""
from base import *
from statistics import NormalDist
N=10000;tail=N//20
def es(x):return np.partition(x,tail-1)[:tail].mean()
def sintesi(x):
 r=np.expm1(x);return [(x<-eps).mean(),(np.abs(x)<=eps).mean(),(x>eps).mean(),np.quantile(r,.05),es(r),np.median(r)]
def run():
 ar=[];rel=[];pw=[]
 for m in areas:
  z,v,ix,d=load(m);ix=ix[24:]
  for s in [0,3]:
   log=np.log(v[:,:,s]);a=np.diff(log[...,ix],axis=-1)
   # blocchi precalcolati con la loro escursione interna
   by=[]
   for i,j in zip(ix[:-1],ix[1:]):
    p=log[...,i:j+1]-log[...,i,None]
    by.append((p[...,-1],p.max(-1),p.min(-1),(np.maximum.accumulate(p,axis=-1)-p).max(-1)))
   for k in [6,3,12]:
    b=np.zeros((34,4,91,4))
    for st in range(34):
     x,h,l,dd0=b[st]
     for off in range(k):
      r,hi,lo,draw=by[(st+off)%34]
      dd0[:]=np.maximum(np.maximum(dd0,draw),h-x-lo)
      h[:]=np.maximum(h,x+hi);l[:]=np.minimum(l,x+lo);x+=r
    origins=np.random.default_rng(20261221+k).integers(0,34,(N,12//k))
    totals=np.empty((N,91,4));downs=np.empty_like(totals)
    for start in range(0,N,250):
     t=slice(start,start+250);x=np.zeros((250,91,4));h=x.copy();draw=x.copy()
     for idx in origins[t].T:
      r,hi,lo,w=b[idx].transpose(1,0,2,3)
      draw=np.maximum(np.maximum(draw,w),h-x-lo)
      h=np.maximum(h,x+hi);x+=r
     totals[t]=x;downs[t]=-np.expm1(-draw)
    if k==12:
     np.testing.assert_allclose(b[:23,0].transpose(1,2,0),sums(a,12),atol=2e-13)
     for t in range(23):np.testing.assert_allclose(-np.expm1(-b[t,3]),dd(v[:,:,s,ix[t]:ix[t+12]+1]),atol=1e-13)
    for group,q in gr.items():
     keys=[m,group,scs[s],k]
     for i,n in enumerate(names):
      u=np.median(totals[:,q,i],axis=1);w=np.median(downs[:,q,i],axis=1)
      ar.append([*keys,n,*sintesi(u),np.quantile(w,.95),np.mean(w>=.30)])
     for i,j in pairs:
      u=np.median(totals[:,q,i]-totals[:,q,j],axis=1)
      rel.append([*keys,names[i],names[j],*sintesi(u)])
    if s==0:
     for i in [1,2,3]:
      avg=b[:,0,90,i]-b[:,0,90,0]
      sd=np.std(avg,ddof=1)*np.sqrt(12/k)
      nd=NormalDist();crit=nd.inv_cdf(1-.05/3)
      for months in [36,60]:
       se=sd/np.sqrt(months/12)
       pw.append([m,names[i],k,months,sd,nd.cdf(.01/se-crit),se*(crit+nd.inv_cdf(.8))])
    print(m,s,k,flush=True)
 save('assoluto','area gruppo scenario blocco nome perdita pari utile q05 es05 mediana DD95 DD30',ar)
 save('relativo','area gruppo scenario blocco nome ref sotto pari sopra q05 es05 mediana',rel)
 save('potenza','area nome blocco mesi volAnnua potenza minimo80',pw)
if __name__=='__main__':run()
