from base195 import *
duration=(pd.Timestamp('2026-11-02')-pd.Timestamp('2024-01-02')).days/365.2425
def main():
 a=[];keys=[];base=[];new=[];rows=[]
 for m in areas:
  z=np.load(T/f'conti_{m}.npz');y=z['y'];b=len(a)
  for i in z['hs']:
   if i:
    new.append(len(a));base.append(b)
    keys.extend((m,sectors[i],g,k,r) for g in gr for r in ['integro','UNICA'] for k in names[int(r=='UNICA'):4])
   a.append(y[i,:,:4,0,41:75])
 assert len(keys)==532
 A=np.array(a).reshape(-1,34)/duration
 for h in [6,3,12]:
  rng=np.random.default_rng(20261222+h)
  ix=((rng.integers(0,34,(4000,(34+h-1)//h,1))+np.arange(h))%34).reshape(4000,-1)[:,:34]
  freq=np.array([np.bincount(u,minlength=34) for u in np.vstack((np.arange(34),ix))])
  samples=[]
  for t in np.array_split(freq,80):
   g=np.expm1(t@A.T).reshape(len(t),len(a),91,4)
   sc=np.stack([g[:,:,90],np.median(g[:,:,:90],axis=2)],2)
   r=sc[:,new]
   samples.append(np.concatenate([r-sc[:,base],r[...,1:]-r[...,:1]],-1).reshape(len(t),-1))
  z=np.concatenate(samples);obs=z[0];sim=z[1:]
  sd=sim.std(axis=0,ddof=1);ok=sd>eps
  mx=(abs(sim[:,ok]-obs[ok])/sd[ok]).max(axis=1);q=np.quantile(mx,.95,method='higher')
  for j,key in enumerate(keys):
   rad=q*sd[j] if ok[j] else np.nan
   rows.append([h,*key,obs[j],sd[j],obs[j]-rad,obs[j]+rad,q,int(ok[j])])
  print(h,q,int(ok.sum()),int(((abs(obs)>q*sd)&ok).sum()))
 save('bande','blocco area esclusione gruppo modello contro delta sd lo hi q utilizzabile',rows)
if __name__=='__main__':main()
