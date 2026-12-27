import sys,os,numpy as np
from pathlib import Path
root=Path.cwd()
sys.path[0]=str(root/"W10")
import selezione as s
for m in ['TR','USA','EU']:
 z=s.model.market(m)
 a=np.load(root/'W10'/f'{m}_obiettivi.npz')
 for key,g,ix,pp in s.storici(m,z,s.ct.pred):
  if key not in ('H_UNICA','H_E0013'):continue
  for x,label in zip(g,'ids weights mode brake cap shock'.split()):
   np.testing.assert_array_equal(x,a[key+'_'+label])
  print(m,key,len(ix),'OK',flush=True)
