"""Rigenerazione locale dei piani a partire dai dati storici e dai segnali a monte congelati."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path('W19').absolute()))
import piani as p
from piani import *
def verify(g):
 for m in M:
  b=p.H[m];keep=U[f'{g}_{m}_B']
  f=ridge(b,keep)
  for k,(v,w) in histplan(b,keep).items():f[k]=v;f[k+'_mode']=w
  with np.load(W/'piani'/g/f'{m}_B.npz') as prev:
   assert set(f)==set(prev.files)
   for k,x in f.items():np.testing.assert_array_equal(x,prev[k],err_msg=f'{m}_{g}_{k}')
  np.savez_compressed(root/'W25/privato'/f'plan_{g}_{m}.npz',**f)
 print(g,flush=True)
if __name__=='__main__':
 p.fc=sel.load_fc()
 p.H={m:hist(m) for m in M}
 with mp.get_context('fork').Pool(5) as pool:pool.map(verify,groups,chunksize=1)
