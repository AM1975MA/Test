"""Ricrea i conti col broker nativo su piani e pesi congelati, senza toccare EQ02."""
import sys
sys.path.insert(0,'stock')
import conto as ref
from pathlib import Path
import numpy as np
root=Path('tmp06/unica')
root.mkdir(parents=True,exist_ok=True)
for k in ['q','pesi','rank']:
    src=Path('tmpstock')/(k+'.npz')
    target=root/src.name
    if not target.exists():target.symlink_to('../../'+str(src))
    assert target.resolve()==src.resolve()
ref.T=ref.OUT=root
ref.run()
fresh=np.load(root/'conti.npz')
for key,v in np.load('tmpstock/conti.npz').items():
    np.testing.assert_array_equal(v,fresh[key])
print('OK UNICA A originale, eseguiti e saldi identici')
