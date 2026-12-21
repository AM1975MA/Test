from score import *
Q=np.stack([read(m)[0][:,:,0,-34:] for m in markets])
valid=[0,2,3,4,5,6,7,8,9]
period=(np.datetime64("2026-11-02")-np.datetime64("2024-01-02")).astype(int)/365.2425
rows=[]
N=4000
for h in [6,3,12]:
 gen=np.random.default_rng(20261221+h)
 idx=(gen.integers(34,size=(N,int(np.ceil(34/h)),1))+np.arange(h))%34
 idx=idx.reshape(N,-1)[:,:34]
 counts=np.vstack([np.ones(34),np.stack([np.bincount(d,minlength=34) for d in idx])])
 delta=[];full=[];needed=[]
 for batch in np.array_split(counts,80):
  x=Q.reshape(-1,34).T
  r=np.expm1(x)
  g=np.expm1((batch@x)/period)
  av=batch@r/34
  var=(batch@(r*r)-34*av**2)/33
  down=(batch@(np.minimum(r,0.)**2))/34
  with np.errstate(divide='ignore',invalid='ignore'):
   sh=np.sqrt(12)*av/np.sqrt(var)
   so=np.where(down<=0,np.nan,np.sqrt(12)*av/np.sqrt(down))
  data=np.stack((g,sh,so),axis=-1).reshape(len(batch),3,91,10,3)
  full.append(np.isfinite(data).all(axis=(1,2,3,4)))
  needed.append(np.isfinite(data[:,:,:,valid]).all(axis=(1,2,3,4)))
  b=np.stack((np.median(data[:,:,:90],axis=2),data[:,:,90]),axis=2)
  scores=np.stack([b[:,:,:,9]-b[:,:,:,j] for j in refs]+[b[:,:,:,9]-b[:,:,:,7]-b[:,:,:,6]+b[:,:,:,4]],axis=3)
  delta.append(scores.reshape(len(batch),-1))
 z=np.concatenate(delta);ok=np.concatenate(needed)
 base=z[0];b=z[1:][ok[1:]];sd=np.std(b,axis=0,ddof=1)
 max_dev=(abs(b-base)/sd).max(axis=1);q=np.quantile(max_dev,.95,method='higher')
 print(h,len(b),np.concatenate(full)[1:].sum(),q,(abs(base)>sd*q).sum(),flush=True)
 for j,(m,k,comp,metric) in enumerate([(m,s,c,k) for m in markets for s in ['panieri','catalogo'] for c in refs+[-1] for k in ['CAGR','Sharpe','Sortino']]):
  rows.append([h,m,k,'X',names[comp] if comp>=0 else 'interazione',metric,len(b),q,base[j],sd[j],base[j]-sd[j]*q,base[j]+sd[j]*q,*np.percentile(b[:,j],[2.5,97.5])])
pd.DataFrame(rows,columns='block area gruppo strategia riferimento metrica n q d sd lo hi q025 q975'.split()).to_csv(dst/'bande.csv',index=False)

