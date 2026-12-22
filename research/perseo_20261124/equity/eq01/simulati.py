"""Solo verifica tecnica in una cartella separata dai dati reali."""
import numpy as np
from pathlib import Path
assert not Path('tmpstock/raw').exists() and not Path('tmpstock/prezzi.npz').exists()
q=np.load('tmp/prices_USA.npz')
d=q['dates']
rng=np.random.default_rng(42)
n=55
x=rng.normal(.0003,.018,(len(d),n))
c=100*np.exp(x.cumsum(axis=0))
o=c*np.exp(rng.normal(0,.01,c.shape))
np.savez_compressed('tmpstock/prezzi.npz',dates=d,tickers=np.array(['SIM%03d'%i for i in range(n)]),sector=np.array(['settore%d'%(i%11) for i in range(n)]),O=o,C=c,H=np.maximum(o,c)*1.01,L=np.minimum(o,c)*.99,volume=np.ones_like(o))
