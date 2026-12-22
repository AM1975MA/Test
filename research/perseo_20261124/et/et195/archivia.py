"""Salvataggio senza perdita per singola area. Compressione zstd dopo ordinamento per paniere e modello."""
from base195 import *
import subprocess,hashlib
def convert(m,restore):
 z=np.load(T/f'conti_{m}.npz');a=z['pointers'].transpose(1,2,0).ravel()
 order=a[np.sort(np.unique(a,return_index=True)[1])]
 f=T/f'ordini_{m}.npz';tmp=T/f'serie_{m}.npz';compressed=T/f'serie_{m}.npz.zst'
 if restore:
  subprocess.run(['zstd','-qdf',str(compressed),'-o',str(tmp)],check=True)
  order=order.argsort()
 src=np.load(tmp if restore else f);sz=src['sizes'];off=np.r_[0,sz.sum(1).cumsum()]
 fills=src['fills'];r=np.empty_like(fills)
 p=0
 for j in order:
  sub=fills[off[j]:off[j+1]];r[p:p+len(sub)]=sub;p+=len(sub)
 assert p==len(fills)
 del fills
 func=np.savez_compressed if restore else np.savez
 func(f if restore else tmp,nav=src['nav'][order],sizes=sz[order],fills=r,azioni=src['azioni'][order],check=src['check'].reshape(-1,4,6)[order].reshape(-1,6))
 src.close()
 if not restore:
  subprocess.run(['zstd','-qf','-6','--long=25',str(tmp),'-o',str(compressed)],check=True)
 tmp.unlink()
if __name__=='__main__':
 for m in (sys.argv[2:] or areas):convert(m,sys.argv[1]=='estrai')
