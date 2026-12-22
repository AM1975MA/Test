from aggiorna import *
for m in ('TR','EU','USA'):
 p=np.load('tmp/prices_'+m+'.npz');d=pd.DatetimeIndex(p['dates']);n=len(p['tickers'])-2
 x=pd.DataFrame(np.where(p['low_observed'][:,:n],p['close'][-len(d):],np.nan),index=d,columns=p['tickers'][:-2])
 l=np.load('tmp202/lista_'+m+'.npz')
 for w in [0,1,65,147,*np.where(l['sospesa'])[0]]:
  k=l['ks'][w];v=calcola(x,d[k]);u=calcola(x.iloc[:k],d[k])
  pd.testing.assert_frame_equal(u,v)
  for col in ['entra','esce','rientra']:np.testing.assert_equal(u[col+'_D'].values,l[col][w,1])
  np.testing.assert_equal(u.acquisto_D.values,l['mask'][2,k])
  np.testing.assert_equal(u.acquisto_Q.values,l['mask'][1,k])
 print(m,'strumento verificato')
