"""Riesecuzione EQ05 isolata per EQ08."""
import sys
sys.path.insert(0,'eq05')
import origine,rischio
from pathlib import Path
import numpy as np
for mod in [origine,rischio]:
    mod.tmp=Path('tmp08')
    mod.out=Path('eq08')
    mod.tmp.mkdir(exist_ok=True)
origine.run()
rischio.run()
for stem in ['base','plans']:
    z=np.load('tmp08/'+stem+'.npz')
    for k,v in np.load('tmp07/'+stem+'.npz').items():
        np.testing.assert_array_equal(v,z[k])
print('OK EQ05, replica esatta')
