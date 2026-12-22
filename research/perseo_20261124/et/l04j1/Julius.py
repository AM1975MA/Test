"""Synthetic statistical check. No financial observations or proprietary inputs."""
import numpy as np
from scipy.stats import t
from threadpoolctl import threadpool_limits
rng=np.random.default_rng(180122)
n=34; ns=6000; nb=5000
stats=[]
with threadpool_limits(limits=1):
 for rho in [0,.3,.6]:
  a=rng.standard_normal((ns,n))
  for j in range(1,n):a[:,j]=rho*a[:,j-1]+np.sqrt(1-rho*rho)*a[:,j]
  exact=np.sqrt((n+2*sum((n-j)*rho**j for j in range(1,n)))/n**2)
  quant=.05/8
  z=a.mean(1)/(a.std(axis=1,ddof=1)/np.sqrt(n))
  rates=[np.mean(abs(z)>t.ppf(1-quant,n-1))]
  flags=[]
  for b in [3,6]:
   ix=(rng.integers(n,size=(nb,(n+b-1)//b,1))+np.arange(b)).reshape(nb,-1)[:,:n]%n
   w=np.zeros((nb,n))
   np.add.at(w,(np.arange(nb)[:,None],ix),1/n)
   low=np.hstack([np.mean(w@part.T<=0,axis=0) for part in np.array_split(a,30)])
   flags.append((low<quant).astype(int)-(low>1-quant).astype(int))
   rates.append(np.mean(flags[-1]!=0))
  both=(flags[0]*flags[1]==1)
  rates.append(both.mean())
  stats.append([rho,exact,*rates])
  print(rho,exact,rates, 'MCse',np.sqrt(both.mean()*(1-both.mean())/ns))
np.savetxt("J1_controllo_sintetico.csv",stats,delimiter=',',header="rho,se_teorico,t_iid,blocco3,blocco6,entrambi",comments='')
assert np.allclose(np.loadtxt("J1_controllo_sintetico.csv",skiprows=1,delimiter=','),stats)
