"""Piani per il catalogo originale e le varianti B, C, D e il controllo Q."""
from pesi import *
def process(m):
 z=md.market(m);a=loadpair(m,0);md.choices=lambda m,k:a[k]
 ref=np.load(R/f'tmp192/piani_{m}.npz');w=np.load(T/f'pesi_{m}.npz')['w'];al=np.load(T/f'avvisi_{m}.npz')['alert']
 ids=np.full((455,5,z.n,2),z.cash,np.int64);ww=np.zeros(ids.shape);mode=np.zeros(ids.shape[:-1],np.uint8)
 for j in range(455):
  t=md.path(m,j,'D');r=md.path(m,j,'NO_CLUSTER')
  r.info[z.test,1]=w[j]
  for k,p,key in [(0,t,'U0000'),(1,t,'F7'),(4,r,'E0000')]:
   ids[j,k],ww[j,k]=md.run(p,key,reserve=k!=1,output=True)
   mode[j,k]=p.mode
 for key,x in [('ids',ids),('w',ww),('mode',mode)]:
  np.testing.assert_array_equal(x[:91][:,[0,1,4]],ref[key][:,[0,1,4]],err_msg=key)
 check=np.load(R/f'tmp202b/piani_{m}.npz')
 for key,x in [('ids',ids),('w',ww),('mode',mode),('alert',al)]:
  np.testing.assert_array_equal(x[:182],check[key][np.r_[0:91,182:273]],err_msg=key)
 assert (0<=ids).all() and (ids<=z.cash).all()
 np.savez_compressed(T/f'piani_{m}.npz',ids=ids,w=ww,mode=mode,alert=al,ix=ref['ix'],mesi=ref['mesi'],r=np.tile(ref['r'],5))
 print('piani',m,flush=True)
if __name__=='__main__':
 with mp.get_context('fork').Pool(3) as pool:pool.map(process,['TR','EU','USA'])
