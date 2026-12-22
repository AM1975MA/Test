from analisi import *
def main():
 z=np.load(T/'base.npz');m=z['mesi'][24:];d=pd.DatetimeIndex(z['dates'])
 r=np.diff(np.log(z['nav'][:,:3,0][:,:,m]),axis=-1)
 years=(d[-1]-d[m[0]]).days/365.2425
 keys=[(group,models[a],models[b],met) for group in ['catalogo','panieri'] for a,b in [(1,0),(2,0),(2,1)] for met in ['CAGR','DDmensile','Sharpe','Sortino']]
 rows=[]
 for h in [6,3,12]:
  rng=np.random.default_rng(20261223+h);n=4000
  idx=((rng.integers(0,34,(n,(34+h-1)//h,1))+np.arange(h))%34).reshape(n,-1)[:,:34]
  samples=[]
  for t in np.array_split(np.vstack([np.arange(34),idx]),100):
   l=np.take(r,t,axis=-1).transpose(2,0,1,3)
   a=np.expm1(l);nav=np.exp(np.cumsum(l,axis=-1))
   dd=1-(nav/np.maximum(1,np.maximum.accumulate(nav,axis=-1))).min(-1)
   g=np.expm1(l.sum(-1)/years);u=a.mean(-1)*np.sqrt(12)
   with np.errstate(divide='ignore',invalid='ignore'):
    v=np.stack([g,dd,u/a.std(-1,ddof=1),u/np.sqrt((np.minimum(0,a)**2).mean(-1))],-1)
   score=np.stack([v[:,90],np.median(v[:,:90],axis=1)],1)
   delta=score[:,:,[1,2,2]]-score[:,:,[0,0,1]]
   samples.append(delta.reshape(len(t),-1))
  z2=np.concatenate(samples);obs=z2[0];sim=z2[1:];sim=sim[np.isfinite(sim).all(1)]
  sd=sim.std(axis=0,ddof=1);assert (sd>eps).all()
  q=np.quantile((abs(sim-obs)/sd).max(1),.95,method='higher')
  for j,key in enumerate(keys):rows.append([h,*key,len(sim),q,obs[j],sd[j],obs[j]-q*sd[j],obs[j]+q*sd[j]])
 export('bande','blocco gruppo modello contro metrica validi q delta sd lo hi',rows)
if __name__=='__main__':main()
