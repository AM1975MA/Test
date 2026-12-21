"""Compressione senza perdita dei percorsi privati. Le matrici degli ordini includono prezzi, costi e quantità."""
from comune import *
import io,shutil,zstandard as zstd
def assemble():
 dest=D/'dati';dest.mkdir(exist_ok=True)
 comp=zstd.ZstdCompressor(level=10,threads=2)
 for fname in ['segnali_train','segnali_valid','indice_USA','indice_EU','indice_TR']:
  shutil.copyfile(W/(fname+'.npz'),dest/(fname+'.npz'))
 for name in ['train','valid','senza','nuove']:
  a=np.load(W/(name+'.npy'),mmap_mode='r')
  if name=='nuove':a=a[-4:]
  with (dest/(name+'.zst')).open('wb') as f,comp.stream_writer(f) as sink:
   for j in range(0,len(a),4):
    b=a[j:j+4]
    np.save(sink,b.view('u1').reshape(-1,8).T.copy(),allow_pickle=False)
  print(name,flush=True)
 for m in M:
  with (dest/('ordini_'+m+'.zst')).open('wb') as f,comp.stream_writer(f) as sink:
   for name in sorted(W.glob('ord_'+m+'_*.npz')):
    with np.load(name) as a:
     v=a['fills'];np.save(sink,v,allow_pickle=False);np.save(sink,a['events'],allow_pickle=False);np.save(sink,a['nav'],allow_pickle=False);np.save(sink,a['rs'],allow_pickle=False)
  print(m,flush=True)
def matrix(name,shape):
 a=np.empty(shape,dtype='<f8')
 with (D/'dati'/(name+'.zst')).open('rb') as f,zstd.ZstdDecompressor().stream_reader(f) as p:
  for j in range(0,len(a),4):
   x=np.lib.format.read_array(p,allow_pickle=False)
   a[j:j+4]=x.T.copy().view('<f8').reshape(a[j:j+4].shape)
  assert p.read(1)==b''
 return a
def orders(m):
 with (D/'dati'/('ordini_'+m+'.zst')).open('rb') as f,zstd.ZstdDecompressor().stream_reader(f) as rd:
  for start in range(0,301,25):
   yield start,tuple(np.lib.format.read_array(rd,allow_pickle=False) for _ in range(4))
  assert rd.read(1)==b''
if __name__=='__main__':assemble()
