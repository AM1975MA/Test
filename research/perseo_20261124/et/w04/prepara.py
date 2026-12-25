"""Genera interfaccia e controllo senza blocco a partire dai sorgenti W03 verificati."""
from pathlib import Path
src=Path('W03/unica.py').read_text()
cpp=Path('et207/conto.cpp').read_text()
assert cpp.count('gates[j].stop(k,raw,ref,fast);')==1
Path('W04/libero.cpp').write_text(cpp.replace('gates[j].stop(k,raw,ref,fast);','/* rientro dalla prossima apertura */'))
def change(a,b):
 global src
 assert src.count(a)==1,a
 src=src.replace(a,b)
change('fn.restype=i','''fn.restype=i
freefn=build('W04/libero.cpp','run_et196')
freefn.argtypes=fn.argtypes
freefn.restype=i''')
change("def run(ix,pairs,sc='base',end=None):","def run(ix,pairs,sc='base',end=None,info=None,barrier='normale',mode0=None):")
change("ids,w,mode=targets(ix,pairs,n)","""ids,w,mode=targets(ix,pairs,n,info=info)
    if mode0 is not None: mode=mode0.copy()
    dist=fixed if barrier!='off' else np.ones_like(fixed)
    engine=freefn if barrier=='libero' else fn""")
change('nt=fn(','nt=engine(')
change('fixed.ctypes.data','dist.ctypes.data')
change("rec=dict(ordini=nt","rec=dict(investito=100*(invested[ix[0]:]/nav[1+ix[0]:]).mean(),ordini=nt")
Path('W04/motore.py').write_text(src)
