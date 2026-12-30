"""F22 I, ricalcolo delle misure usando lo stesso verificatore contabile di F22 e D."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path('f22/audit').resolve()))
import verifica as v
v.F22='P'
tot=[];mis=[]
dest=Path('f22/contrasto');dest.mkdir(exist_ok=True)
for m in ['TR','USA','EU']:
    t,r=v.verifica(*map(Path,['orig','sim8','sim13r','sim17r','sim22i']),dest,m)
    tot.extend(t);mis.extend(r)
v.scrivi(dest/'totali.csv',tot)
v.scrivi(dest/'misure.csv',mis)
