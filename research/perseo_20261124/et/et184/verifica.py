"""Riscontro breve ET184 a partire dai dati dell'archivio privato."""
from pacchetto import *
def verify():
 assert seal()
 if (D/'SHA256SUMS').exists():
  for line in (D/'SHA256SUMS').read_text().splitlines():
   sha,k=line.split('  ',1)
   with (D/k).open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==sha,k
  print('Impronte del pacchetto verificate.',flush=True)
 assert not any(v in sys.argv for v in ['-O'])
 R=list(json.loads((O/'ricomposte.json').read_text()))
 z=np.empty((len(R),301,3,4,67));tab=pd.read_csv(O/'risultati.csv.gz')
 n=0
 for stage,rs,tag in [('train',train,'scelta'),('valid',np.r_[valid,0],'verifica')]:
  a=matrix(stage,(len(rs),3,N,4,67))
  assert np.max(abs(a[...,0]-np.expm1(a[...,C:].sum(-1)/Y)))<1e-10
  assert np.max(abs(a[...,0]-np.expm1(np.log(a[...,8]/a[...,7])/Y)))<1e-10
  assert (rs==np.load(D/'dati'/('segnali_'+stage+'.npz'))['r']).all()
  for k,key in enumerate(R[:-4]):
   src={'R0':'E0000_01000','R1':'E0000_01100'}.get(key,key)
   z[k,rs]=a[:,:,idc(src)]
  for i,t in enumerate(M+['TUTTI']):
   b=a[rs!=0]
   panel=b[:,i] if i<3 else b.reshape(-1,N,4,67)
   ref=tab[(tab.fase==tag)&(tab.area==t)].set_index('modello').loc[K]
   for pred,name in [(np.median(panel[:,:,0,0],0),'med'),(np.quantile(panel[:,:,0,1],.9,axis=0),'dd90')]:
    np.testing.assert_allclose(pred,ref[name],atol=1e-11,rtol=0)
   n+=len(ref)
  if '--confronta' in sys.argv:np.testing.assert_array_equal(a,np.load(W/(stage+'.npy'),mmap_mode='r'))
  del a,panel,b
 z[-4:]=matrix('nuove',(4,301,3,4,67))
 raw=matrix('senza',(len(R),301,3,1,67))
 if '--confronta' in sys.argv:
  np.testing.assert_array_equal(z,np.load(W/'nuove.npy'));np.testing.assert_array_equal(raw,np.load(W/'senza.npy'))
 u=pd.read_csv(O/'ricomposizione.csv')
 for i,m in enumerate(M):
  for tag,rs in [('scelta',train),('verifica',valid),('tutti',np.arange(1,301)),('catalogo',[0])]:
   t=u[(u.fase==tag)&(u.area==m)].set_index('modello').loc[R]
   np.testing.assert_allclose(np.median(z[:,:,i,:,0][:,rs],axis=1),t[['med','cost','lag','joint']],atol=1e-11,rtol=0)
   np.testing.assert_allclose(np.median(raw[:,:,i,0,0][:,rs],axis=1),t.senza,atol=1e-11,rtol=0)
   np.testing.assert_allclose(np.quantile(z[:,:,i,0,1][:,rs],.9,axis=1),t.dd90,atol=1e-11,rtol=0)
   n+=len(R)
 audit=pd.read_csv(O/'riscontro_ordini.csv.gz');tot=0
 for i,m in enumerate(M):
  ind=np.load(D/'dati'/('indice_'+m+'.npz'));dt0=int(ind['start'])
  for start,(f,e,nav,rs) in orders(m):
   if '--confronta' in sys.argv:
    ref=np.load(W/f'ord_{m}_{start:03}.npz')
    for key,v in zip(['fills','events','nav','rs'],[f,e,nav,rs]):np.testing.assert_array_equal(v,ref[key])
   assert (f['day']<len(ind['date'])).all() and (f['id']<len(ind['tickers'])).all()
   assert np.max(abs(f['fee']-1-.0015*abs(f['qty']*f['price'])))<1e-8
   tot+=len(f)
   if len(rs):
    v=nav.reshape(len(rs),len(R),-1)
    np.testing.assert_allclose(v[:,:,[0,-1]],z[:,:,i,0,7:9][:,rs].transpose(1,0,2),atol=1e-7,rtol=0)
    np.testing.assert_allclose(1-(v/np.maximum.accumulate(v,axis=-1)).min(-1),z[:,:,i,0,1][:,rs].T,atol=1e-10,rtol=0)
 assert tot==audit.ordiniTot.sum()
 print(n,'riepiloghi di area e campione verificati.',tot,'eseguiti simulati riconciliati con il totale.')
if __name__=='__main__':verify()
