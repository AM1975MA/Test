"""Controlli sui file dell'archivio e confronto integrale con ET184."""
from campioni import *
import gzip
def lettura():
 sigillo()
 a,r=leggi('conti');u,_=leggi('raw');x,rp=leggi('coppie')
 assert np.array_equal(r,rp) and a.shape==(301,3,18,4,75) and np.isfinite(a).all() and np.isfinite(u).all()
 t=DATE[:,58]-DATE[:,24]
 np.testing.assert_allclose(np.expm1(a[...,41:].sum(-1)*365.2425/t[None,:,None,None]),a[...,9],rtol=0,atol=2e-14)
 np.testing.assert_allclose(np.expm1(a[...,17:].sum(-1)*365.2425/(DATE[:,58]-DATE[:,0])[None,:,None,None]),a[...,0],rtol=0,atol=2e-14)
 assert (a[:,:,7:,: ,17:41]==a[:,:,:1,:,17:41]).all()
 np.testing.assert_array_equal(a[:,2,IDX('DIN')],a[:,2,IDX('G1')])
 np.testing.assert_array_equal(a[:,2,IDX('FAV')],a[:,2,IDX('R3')])
 for col,j in [(9,0),(10,1),(0,2)]:
  np.testing.assert_allclose(a[:,0,:,0,col],u[:,0,:,0,j],atol=1.e-12,rtol=0)
 sol,tab=front(a[:210])
 for k,v in sol.items():assert v==SCELTE[k]
 log=pd.read_csv(OUT5/'cronologia.csv')
 margin=(pd.to_datetime(log.cutoff)-pd.to_datetime(log.ultimoEsito)).dt.days
 assert margin.min()>=0 and len(log)==48
 assert np.all(x[:,:,17]<x[:,:,16])
 nr=0
 for fase,ix in [('train',slice(0,210)),('valid',slice(210,None))]:
  sig=np.load(TMP/f'segnali_{fase}.npz')
  assert np.array_equal(sig['r'],r[ix]) and np.array_equal(sig['w'],policies(x[ix],sig['pred']))
  assert (sig['w'][np.broadcast_to((x[ix,:,9]<START)[:,None,:],sig['w'].shape)]==.5).all()
  stats=pd.read_csv(OUT5/f'audit_{fase}.csv');assert stats.NAV.max()<1.e-6 and stats.px.max()<1.e-10 and stats.fee.max()<1.e-8
  for i,area in enumerate(AREE):
   p=np.load(TMP/f'indice_{area}.npz');dates=p['date'].astype('datetime64[D]').astype(int)
   first=int(np.searchsorted(dates,DATE[i,24]));assert dates[first]==DATE[i,24]
   ids=np.zeros((301,18),int);fees=np.zeros_like(ids,float);tot=0
   for f in sorted(TMP.glob(f'ordini_{fase}_{area}_*.npz')):
    v=np.load(f)['fills'];tot+=len(v)
    assert np.isin(v['r'],r[ix]).all() and v['day'].max()<len(dates) and v['id'].max()<len(p['tickers'])
    np.testing.assert_allclose(v['fee'],1+abs(v['qty']*v['price'])*.0015,rtol=0,atol=1e-8)
    q=v[(v['day']>=first)&(v['day']<len(dates)-1)]
    np.add.at(ids,(q['r'],q['mod']),1);np.add.at(fees,(q['r'],q['mod']),q['fee'])
   assert tot==stats.query("area==@area and scenario=='base'").ordini.sum()
   nr+=tot
   np.testing.assert_array_equal(ids[r[ix]],a[ix,i,:,0,11])
   np.testing.assert_allclose(fees[r[ix]],a[ix,i,:,0,13],rtol=0,atol=1.e-8)
 print('Conti e scelte verificati. Eseguiti simulati di base',nr,'Intervallo minimo fra esito e data limite',margin.min(),flush=True)
 for nome,attesi in [('conto',54),('previsioni',44)]:
  tab=pd.read_csv(OUT5/f'bande_{nome}.csv')
  assert len(tab)==3*attesi and (tab.famiglia==attesi).all()
  assert (tab[~tab.variabile].delta.abs()<1e-12).all()
  assert not ((tab.blocco==6)&((tab.lo95>0)|(tab.hi95<0))).any()
 print('Controlli delle bande superati')
def confronta():
 sys.path.insert(0,str(BASE185/'et184'))
 import pacchetto as orig
 a,r=leggi('conti');raw,_=leggi('raw')
 nomi=list(json.loads((orig.O/'ricomposte.json').read_text()))
 nuove=orig.matrix('nuove',(4,301,3,4,67))
 senza=orig.matrix('senza',(len(nomi),301,3,1,67))
 rows=[]
 for stage,sl in [('train',slice(0,210)),('valid',slice(210,None))]:
  sel=r[sl];d=orig.matrix(stage,(len(sel),3,orig.N,4,67))
  assert np.array_equal(sel,np.load(orig.D/'dati'/f'segnali_{stage}.npz')['r'])
  for j,key in enumerate(STOR):
   b=nomi.index(key)
   target=nuove[b-len(nomi),sel] if b>=len(nomi)-4 else d[:,:,orig.idc(key)]
   vals=np.concatenate([a[sl,:,j,:,:9],a[sl,:,j,:,17:]],-1)
   np.testing.assert_array_equal(vals,target)
   np.testing.assert_array_equal(raw[sl,:,j,0,2],senza[b,sel,:,0,0])
   rows.append([stage,key,len(sel)*3*4,vals.size,np.max(abs(vals-target)),len(sel)*3])
  del d
 save(pd.DataFrame(rows,columns='fase modello conti4 valori errore conti_senza_D2'.split()),'parita_ET184.csv')
 print('Parità esatta delle sette strategie di ET184 nei quattro scenari e del CAGR a 58 mesi senza integrazioni.')
def riscontro(dest):
 import hashlib
 for f in sorted((dest/'out').glob('*')):
  if f.name=='schema.json':continue
  def digest(g):
   op=gzip.open if g.suffix=='.gz' else open
   with op(g,'rb') as h:return hashlib.file_digest(h,'sha256').hexdigest()
  assert digest(f)==digest(OUT5/f.name),f.name
 print('Tutti i file di risultato replicati.')
 for f in (dest.parent/'tmp185').glob('*.npz'):
  with np.load(f) as x,np.load(TMP/f.name) as y:
   assert x.files==y.files
   for k in x.files:np.testing.assert_array_equal(x[k],y[k])
 print('Matrici, segnali, ordini e indici replicati senza divergenze.')
if __name__=='__main__':
 lettura()
 if '--et184' in sys.argv:confronta()
 if '--confronta' in sys.argv:riscontro(Path(sys.argv[sys.argv.index('--confronta')+1]))
