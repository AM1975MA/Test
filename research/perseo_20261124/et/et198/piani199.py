from pesi199 import *
m='TR';z=md.market(m);a=loadpair(m,0);md.choices=lambda m,k:a[k]
ref=np.load('tmp192/piani_TR.npz');w=np.load(T/'pesi_TR.npz')['w'];alert=np.load(T/'avvisi_TR.npz')['alert']
ids=np.full((182,5,z.n,2),z.cash,np.int64);ww=np.zeros(ids.shape);mode=np.zeros(ids.shape[:-1],np.uint8)
for j in range(len(ids)):
 t=md.path(m,j,'D');r=md.path(m,j,'NO_CLUSTER')
 r.info[z.test,1]=w[j]
 for k,p,key in [(0,t,'U0000'),(1,t,'F7'),(4,r,'E0000')]:
  ids[j,k],ww[j,k]=md.run(p,key,reserve=k!=1,output=True)
  mode[j,k]=p.mode
for key,x in [('ids',ids),('w',ww),('mode',mode)]:
 np.testing.assert_array_equal(x[-1,[0,1,4]],ref[key][-1,[0,1,4]],err_msg=key)
assert (0<=ids).all() and (ids<=z.cash).all()
np.savez_compressed(T/'piani_TR.npz',ids=ids,w=ww,mode=mode,alert=alert,ix=ref['ix'],mesi=ref['mesi'],r=np.r_[ref['r'],np.zeros(91,int)])
print('piani A identici')
