"""Controlli autonomi dell'archivio privato e degli aggregati di verifica ET188."""
from analisi import *
from bande import contrasts
import struct,zstandard as zstd
def verify():
 total=0;de=zstd.ZstdDecompressor()
 for m in M:
  a,names,modes,blocks,sc=load8(m);f=np.load(T/f'conti_{m}.npz');g=np.load(T/f'segnali_{m}.npz')
  assert list(g['names'])==names and np.array_equal(f['k'],g['k'])
  assert not np.intersect1d(f['r'],np.arange(1,301)[np.arange(300)%100<70]).size
  acts=f['azioni'];s=f['avvisi'];v=f['y'];idx=f['k'];au=f['audit']
  assert (np.where(acts!=0,s[:,:,:,None,:],0)==acts).all()
  assert np.array_equal((acts!=0).sum(-1),v[...,75])
  assert not (acts[:,:,15:,:,:][...,~g['grant']]).any()
  assert not acts[:,:,0].any()
  assert np.array_equal(v[:,names.index('DIN'),15:18],v[:,names.index('DIN'),18:21])
  assert au[...,1].max()<1.e-6 and au[...,2].max()<1.e-8 and au[...,3].max()<1.e-10 and au[...,4:].min()>-1.e-6
  assert (blocks[:,:,2]==blocks[:,:,3:].sum(2)).all()
  assert (v[:,:,15,0,75]<=blocks[:,:,7]).all()
  tab=pd.read_csv(out/('conto_'+m+'.csv.gz'));q=tab.query('taglia==0')
  np.testing.assert_allclose(q.cagr,np.median(a[:-1,:,0,9],0),atol=1.e-11,rtol=0)
  assert np.array_equal(q.entroRischio,(a[:-1,:,:,10]-a[:-1,:1,:,10]<=.01+1.e-12).all(2).sum(0))
  assert len(tab)==1680
  with (T/f'ordini_{m}.zst').open('rb') as p:
   sm=0;length=16*21*4*2
   for j in range(len(v)):
    size=struct.unpack('<I',p.read(4))[0];raw=de.decompress(p.read(size))
    num=np.frombuffer(raw[:length],'<u2').reshape(16,4,21)
    assert np.array_equal(num.transpose(0,2,1),au[j,...,0])
    assert len(raw)==length+29*int(num.sum())
    sm+=int(num.sum())
   assert not p.read(1)
  assert sm==pd.read_csv(out/f'audit_{m}.csv').ordini.sum()
  total+=sm;print(m,sm,'eseguiti verificati',flush=True)
 x=pd.read_csv(out/'bande.csv.gz');_,labels=contrasts(names,modes)
 assert len(x)==6*len(labels) and set(x.contrasto)==set(labels)
 for market in ['TUTTI','TR']:
  z=pd.read_csv(out/('conto_'+market+'.csv.gz')).query('taglia==0')
  dic=dict(zip(z.strategia+':'+z.modo,z.cagr))
  d=x[x.area==market]
  delta=[dic[left]-dic[right] for left,right in (k.split('/') for k in d.contrasto)]
  np.testing.assert_allclose(delta,d.delta,rtol=0,atol=1.e-10)
 n=0
 with (T/'omissioni_TR.zst').open('rb') as f:
  while tag:=f.read(4):
   val=de.decompress(f.read(struct.unpack('<I',tag)[0]))
   j,i,b,sc=struct.unpack('<4H',val[:8])
   assert acts[j,i,15,sc,b] and (len(val)-8-81*8)%29==0
   n+=1
 assert n==np.count_nonzero(acts[:-1,:,15,0])+np.count_nonzero(acts[-1,:,15])
 print('Totale',total,'eseguiti',n,'omissioni singole',len(labels)*2,'contrasti per lunghezza')
if __name__=='__main__':verify()
