from analisi import *
def run_bands():
 rows=[];n=4000
 chosen=[0,2,3,4,5,6,7,8,9]
 x=np.array([load(m,34)[1][:,chosen,0] for m in areas])
 duration=int((np.datetime64('2026-11-02')-np.datetime64('2024-01-02')).astype(int))/365.2425
 keys=[(m,q,labels[i] if i>=0 else 'X-C',labels[b] if i>=0 else 'B-A',k) for m in areas for q in ['panieri','catalogo'] for i,b in pairs+[(-1,-1)] for k in ['CAGR','Sharpe','Sortino']]
 for h in [6,3,12]:
  rng=np.random.default_rng(20261221+h)
  idx=((rng.integers(0,34,(n,(34+h-1)//h,1))+np.arange(h))%34).reshape(n,-1)[:,:34]
  samples=[]
  for t in np.array_split(np.vstack([np.arange(34),idx]),160):
   a=np.take(x,t,axis=-1).transpose(3,0,1,2,4)
   g=np.expm1(np.log1p(a).sum(-1)/duration);v=a.mean(-1)*np.sqrt(12)
   with np.errstate(divide='ignore',invalid='ignore'):
    so=np.sqrt((np.minimum(a,0)**2).mean(-1))
    sh=a.std(-1,ddof=1)
    Z=np.stack([g,np.where(sh>0,v/sh,np.nan),np.where(so>0,v/so,np.nan)],axis=-1)
   scores=np.stack([np.median(Z[:,:,:90],axis=2),Z[:,:,90]],axis=2)
   u=np.stack([scores[:,:,:,chosen.index(i)]-scores[:,:,:,chosen.index(b)] for i,b in pairs],axis=3)
   inter=u[:,:,:,3]-scores[:,:,:,chosen.index(6)]+scores[:,:,:,chosen.index(4)]
   samples.append(np.concatenate([u,inter[:,:,:,None,:]],axis=3).reshape(len(t),162))
  z=np.concatenate(samples);obs=z[0];sim=z[1:];ok=np.isfinite(sim).all(1);sim=sim[ok]
  sd=sim.std(axis=0,ddof=1);assert (sd>1.e-12).all()
  mx=(abs(sim-obs)/sd).max(axis=1);q=np.quantile(mx,.95,method='higher')
  lo,hi=np.quantile(sim,[.025,.975],axis=0)
  for j,key in enumerate(keys):rows.append([h,*key,len(sim),q,obs[j],sd[j],obs[j]-q*sd[j],obs[j]+q*sd[j],lo[j],hi[j]])
  print(h,len(sim),q,int((abs(obs)>q*sd).sum()),flush=True)
 save(pd.DataFrame(rows,columns='block area gruppo strategia riferimento metrica n q d sd lo hi p025 p975'.split()),'bande.csv')
if __name__=='__main__':run_bands()
