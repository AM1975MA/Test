"""Bande congiunte ET188. Stesso bootstrap di campioni.py ET185, applicato a tutti i contrasti insieme."""
from analisi import *
NBOOT=4000
def campiona(h,n=34):
 rng=np.random.default_rng(20261221+h)
 idx=(rng.integers(0,n,(NBOOT,(n+h-1)//h,1))+np.arange(h))%n
 idx=idx.reshape(NBOOT,-1)[:,:n]
 counts=np.zeros((NBOOT,n));np.add.at(counts,(np.arange(NBOOT)[:,None],idx),1.)
 assert (counts.sum(1)==n).all()
 return np.vstack([np.ones(n),counts])
def banda(d,names,h):
 # asse 0 = osservato, poi 4.000 simulazioni. Assi 1 e 2 indicano le due popolazioni e i contrasti.
 assert d.shape==(NBOOT+1,2,len(names)) and np.isfinite(d).all()
 obs=d[0];sim=d[1:];sd=sim.std(axis=0,ddof=1);ok=sd>1e-12
 mx=(np.abs(sim-obs)/np.where(ok,sd,np.inf)).max(axis=(1,2))
 q=np.quantile(mx,.95,method='higher');ind=np.quantile(sim,[.025,.975],axis=0)
 rows=[]
 for i,a in enumerate(['TUTTI','TR']):
  for j,k in enumerate(names):
   v=obs[i,j];s=sd[i,j];l=u=p=np.nan
   if ok[i,j]:
    l,u=v-q*s,v+q*s
    p=(1+np.sum(mx>=abs(v)/s))/(NBOOT+1)
   rows.append([a,h,k,v,s,*ind[:,i,j],l,u,p,q,ok[i,j],len(names)*2,ok.sum()])
 return pd.DataFrame(rows,columns='area blocco contrasto delta se q025 q975 lo95 hi95 pMax critico variabile famiglia attivi'.split())

def contrasts(names,modes):
 a,b,base=ids(names,modes);loc=lambda k:names.index(k)*len(modes)
 idx=list(dict.fromkeys([(i,0) for i in range(1,len(a))]+[(i,int(j)) for i,j in enumerate(base) if j and i!=j]+[(loc(k),loc('DIN')) for k in names if k!='DIN']+[(loc(x),loc(y)) for x,y in [('E0414','E14'),('E0414','E0013'),('E0414+C','E0414'),('A10','A00'),('S10','S00'),('S11','S10'),('DIN','R3'),('DIRETTO','R3')]]))
 return np.array(idx).T,[a[i]+':'+b[i]+'/'+a[j]+':'+b[j] for i,j in idx]
def middle(x):
 n=x.shape[-1]//2
 y=np.partition(x,[n-1,n],axis=-1)[...,n-1:n+1]
 return np.expm1(y).mean(-1)
def run():
 pieces=[];chk=[]
 for mi,m in enumerate(M):
  y,n,k,*_=load8(m)
  pieces.append(y[:-1,:,0,41:75]*365.2425/DUR[mi,24:].sum())
  chk.append(y[:-1,:,0,9])
 (ix,iy),labels=contrasts(n,k)
 v=np.ascontiguousarray(np.concatenate(pieces).transpose(2,1,0).reshape(34,-1))
 frames=[]
 for h in (6,3,12):
  freq=campiona(h);rows=[]
  for chunk in np.array_split(freq,120):
   x=(chunk@v).reshape(len(chunk),len(n)*len(k),270)
   rows.append(np.stack([middle(x),middle(x[:,:,-90:])],axis=1))
  r=np.concatenate(rows)
  np.testing.assert_allclose(r[0],np.stack([med(np.concatenate(chk)),med(chk[2])]),rtol=0,atol=2.e-13)
  frames.append(banda(r[:,:,ix]-r[:,:,iy],labels,h))
  print(h,frames[-1].shape,frames[-1].variabile.sum(),flush=True)
 f=pd.concat(frames);save(f,'bande.csv.gz')
 save(f[(f.blocco==6)&(f.area=='TR')&(f.contrasto.str.contains(':base/')|f.contrasto.str.contains(':O_7/'))],'bande_TR.csv')
if __name__=='__main__':run()
