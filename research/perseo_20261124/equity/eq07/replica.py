"""Riesecuzione EQ05 isolata per EQ07."""
import sys
sys.path.insert(0,'eq05')
import origine,rischio
from pathlib import Path
import numpy as np
for mod in [origine,rischio]:
    mod.tmp=Path('tmp07')
    mod.out=Path('eq07')
    mod.tmp.mkdir(exist_ok=True)
origine.run()
rischio.run()
for stem in ['base','plans']:
    z=np.load('tmp07/'+stem+'.npz')
    for k,v in np.load('tmp06/'+stem+'.npz').items():
        np.testing.assert_array_equal(v,z[k])
print('OK EQ05, replica esatta')
