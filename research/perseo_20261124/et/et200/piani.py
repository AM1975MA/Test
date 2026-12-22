"""Genera A/B/C da coppie e stime congelate. D ed E agiscono su A prima delle difese del conto."""
from pesi200 import *
def process(m):
 z=md.market(m);a=loadpair(m,0);md.choices=lambda m,k:a[k]
 ref=np.load(R/f'tmp192/piani_{m}.npz');w=np.load(T/f'pesi_{m}.npz')['w'];al=np.load(T/f'avvisi_{m}.npz')['alert']
 ids=np.full((455,5,z.n,2),z.cash,np.int64);ww=np.zeros(ids.shape);mode=np.zeros(ids.shape[:-1],np.uint8)
 for j in range(273):
  t=md.path(m,j,'D');r=md.path(m,j,'NO_CLUSTER')
  r.info[z.test,1]=w[j]
  for k,p,key in [(0,t,'U0000'),(1,t,'F7'),(4,r,'E0000')]:
   ids[j,k],ww[j,k]=md.run(p,key,reserve=k!=1,output=True)
   mode[j,k]=p.mode
 for key,x in [('ids',ids),('w',ww),('mode',mode)]:
  np.testing.assert_array_equal(x[:91][:,[0,1,4]],ref[key][:,[0,1,4]],err_msg=key)
  x[273:364]=x[364:]=x[:91]
 alert=np.concatenate([al,al[:91],al[:91]])
 assert (0<=ids).all() and (ids<=z.cash).all()
 u=np.load(T/f'ordine_{m}.npz');p=u['p'];v=np.load(R/f'tmp198/adattivo_{m}.npz')
 np.testing.assert_array_equal(u['dates'],v['dates'])
 low=np.column_stack((~v['mask'][1],np.zeros(34,bool)))
 factor=np.column_stack((1-.25*np.maximum(0,1-2*np.nan_to_num(p,nan=.5)),np.ones(34)))
 zz=np.load(R/f'tmp/prices_{m}.npz')
 cl=zz['close'][-z.n:];valid=zz['low_observed'][:,:z.cash]&(cl>0)
 good=np.zeros((z.n,z.cash+1),bool)
 good[22:,:z.cash]=valid[21:-1]&valid[:-22]&(cl[21:-1]>cl[:-22])
 ev=pd.read_csv(R/f'et186/out/calendario_{m}.csv');review=np.isin(np.arange(z.n),ev.k)
 plan=np.isin(np.arange(z.n),z.ix)
 assert review[z.ix[z.ix>=z.months[24]]].all()
 first=z.ix[z.ix>=z.months[24]][0]
 starts=np.flatnonzero(plan&(np.arange(z.n)>=first))
 rows=[]
 for col in [0,4]:
  i=ids[:91,col];base=ww[:91,col];wd=ww[273:364,col];we=ww[364:,col]
  # Sulle due colonne riconosci il titolo anche se cambia lato fra piani.
  waiting=np.zeros((91,2),bool)
  for t in range(first,z.n-1):
   if plan[t]:
    h=np.searchsorted(u['dates'],z.days[t].to_datetime64(),'right')-1
    assert 0<=h<34
   it=i[:,t];pos=base[:,t]>0
   wd[:,t]=base[:,t]*factor[h,it]
   prev=(it[:,:,None]==i[:,t-1,None,:])&(base[:,t-1,None,:]>0)
   fresh=pos&~prev.any(2)&low[h,it]
   held=pos&(prev&waiting[:,None,:]).any(2)
   pending=fresh|held
   release=pending&((~low[h,it])|(good[t,it]&(fresh|review[t])))
   waiting=pending&~release
   we[:,t][waiting]=0
   for j,l in zip(*np.where(fresh|release)):
    rows.append([m,col,j,t,it[j,l],int(fresh[j,l]),int(release[j,l]),int(waiting[j,l]),int(good[t,it[j,l]])])
  for x in [wd,we]:
   assert (x>=0).all() and (x<=base).all()
 np.savez_compressed(T/f'piani_{m}.npz',ids=ids,w=ww,mode=mode,alert=alert,ix=ref['ix'],mesi=ref['mesi'],r=np.tile(ref['r'],5))
 pd.DataFrame(rows,columns='area piano j k id ingresso confermato attesa positivo'.split()).to_csv(T/f'conferme_{m}.csv',index=False)
 print('piani',m,first,len(rows),flush=True)
if __name__=='__main__':
 with mp.get_context('fork').Pool(3) as pool:pool.map(process,['TR','EU','USA'])
