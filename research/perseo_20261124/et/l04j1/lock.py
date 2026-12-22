import numpy as np,pandas as pd,hashlib
D=np.load('Perseo_J1_input.npz')
log=[];pred={}
for m in ('TR','USA','EU'):
 t,f,B,Z,S,cuts=[D[m+k] for k in ('t','f','B','Z','stats','cuts')]
 fam=D[m+'fam']; q=np.zeros((len(t),2))
 for k,cut in enumerate(cuts):
  train=S[S[:,0]<cut];n=len(train);h=train[:,2:].sum(0).reshape(5,5)
  a=t==k;g=fam[a];w=B[a]/np.bincount(g)[g];w/=w.sum()
  assert np.ptp(f[a])==0 and (n==0 or train[-1,0]<cut)
  center=w@Z[a]
  for l,p in enumerate((4,3)):
   b=np.linalg.solve(h[:p,:p]+(.10*n+60)*np.eye(p),h[:p,4])
   q[a,l]=np.clip(f[a]+(Z[a,:p]-center[:p])@b,.01,.99)
   if not l:log.append([m,k,D[m+'dates'][k],cut,train[-1,0] if n else -1,n,train[:,1].sum(),f[a][0],*b])
 assert np.all(q[t==0,0]==f[t==0]) and np.isfinite(q).all()
 P=np.c_[q,B*q[:,0],1-B,B*(1-q[:,0])]
 np.testing.assert_allclose(P[:,2:].sum(1),1)
 assert P.min()>=0 and P.max()<=1
 pred[m]=P
 print(m,len(P),hashlib.sha256(P.round(10).tobytes()).hexdigest())
np.savez_compressed('J1_lock.npz',**pred)
pd.DataFrame(log,columns='area mese data ingresso ultima_uscita date_fit estremi_fit prior bVol bM bG bR'.split()).to_csv('J1_tempi.csv',index=False)
