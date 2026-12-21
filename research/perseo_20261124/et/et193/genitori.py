"""Estrazione dai percorsi originali. Serve solo per rifare i dati di controllo dal pacchetto ET192."""
from motore import *
import hashlib
for m in ['TR','USA','EU']:
 z=np.load(D.parent/f'tmp192/conti_{m}.npz');v=z['nav'];ix=z['mesi']
 assert list(z['labels'])==L and np.array_equal(z['r'],np.r_[71:101,171:201,271:301,0])
 y=z['y'];d=z['giorni'].astype('datetime64[D]')
 np.testing.assert_allclose(np.diff(np.log(v[...,ix]),axis=-1),y[...,17:75],rtol=0,atol=2e-12)
 for h,k in [(34,9),(58,0)]:
  t=ix[-h-1];w=v[...,t:]
  g=(w[...,-1]/w[...,0])**(365.2425/int((d[-1]-d[t]).astype(int)))-1
  dd=(1-w/np.maximum.accumulate(w,axis=-1)).max(-1)
  np.testing.assert_allclose(np.stack([g,dd],-1),y[...,k:k+2],rtol=0,atol=2e-12)
 np.savez_compressed(T/f'controlli_{m}.npz',y=y,r=z['r'],giorni=z['giorni'],ix=ix,azioni=z['azioni'][:,6],pre=v[:,4,:,:ix[24]+1],hashes=np.array([hashlib.sha256(v[:,j].tobytes()).hexdigest() for j in (4,6,7)]))
