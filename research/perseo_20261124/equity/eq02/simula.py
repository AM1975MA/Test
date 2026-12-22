"""EQ02. Stessa esecuzione e verifiche del riferimento, senza sovrascriverlo."""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0,'stock')
import conto,diagnosi
tag=sys.argv[1]
src=Path('tmp02')/tag;dst=Path('eq02/out')/tag;dst.mkdir(exist_ok=True)
for name in ['prezzi.npz']:
 if not (src/name).exists():(src/name).symlink_to('../../tmpstock/'+name)
for mod in (conto,diagnosi):
 mod.T=src;mod.OUT=dst;mod.run()
if tag=='A':
 for k,v in np.load('tmpstock/conti.npz').items():np.testing.assert_array_equal(np.load(src/'conti.npz')[k],v)
 print('A identico su tutte le matrici')
else:
 (src/'q.npz').unlink()
