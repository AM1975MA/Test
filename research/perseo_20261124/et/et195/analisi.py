from base195 import *
def metric(y,n):
 k=9 if n==34 else 0
 g=y[...,k];dd=y[...,k+1]
 dg=g-g[:,:1];d=dd-dd[:,:1];risk=d.max(-1);stress=dg[...,1:].min(-1)
 log=y[:,:,0,75-n:75]
 r=np.expm1(log);u=np.sqrt(12)*r.mean(-1)
 sh=u/r.std(-1,ddof=1);so=u/np.sqrt((np.minimum(0,r)**2).mean(-1))
 assert np.isfinite(sh).all() and np.isfinite(so).all()
 l=log-log[:,:1];s=np.sort(np.maximum(l,0),axis=-1)
 rem=[np.expm1(l.sum(-1)-s[...,-j:].sum(-1)) for j in [1,3]]
 parent=g[...,0]-g[:,[0,0,5,0,0,0],0]
 test=np.stack([dg[...,0]>=.01-eps,risk<=.01+eps,stress>=-eps,rem[1]>eps,g[...,0]>=g[:,4:5,0]-eps,(parent>eps)|np.isin(np.arange(6),[0,3,4,5])],axis=-1)
 return np.stack([g[...,0],dd[...,0],sh,so,y[:,:,0,k+2],y[:,:,0,13 if n==34 else 4],y[:,:,0,14 if n==34 else 3],y[:,:,0,75],dg[...,0],risk,stress,*rem,parent,*[dg[...,j] for j in range(1,4)]],-1),test
if __name__=='__main__':
 rows=[];more=[]
 for m in areas:
  raw=np.load(T/f'conti_{m}.npz');Y=raw['y'];assert np.array_equal(raw['r'],idx)
  for n in [34,58]:
   for i,s in enumerate(sectors):
    a,f=metric(Y[i],n)
    if i==0:base=a
    for group,sl in gr.items():
     med=np.median(a[sl],0);b=np.median(base[sl],0)
     for j,key in enumerate(names[:4]):
      q=a[sl,j];x=q[:,0]-base[sl,j,0];test=f[sl,j]
      rows.append([m,s,n,group,key,*med[j],med[j,0]-b[j,0],np.median(x),med[j,0]-med[0,0],sum(x>eps),sum(x<-eps),sum(q[:,8]>eps),sum(test.all(1)),*test.sum(0)])
     for j in [4,5]:more.append([m,s,n,group,names[j],*med[j,:8]])
 save('esiti','area esclusione mesi gruppo modello cagr dd sharpe sortino ordini costi stop azioni deltaU rischio stress senza1 senza3 deltaBase cost lag joint diffIntegro medianaDiff diffU meglio peggio batteU passa punto rischioOk stressOk residuoOk F7Ok baseOk',rows)
 save('controlli','area esclusione mesi gruppo modello cagr dd sharpe sortino ordini costi stop azioni',more)
