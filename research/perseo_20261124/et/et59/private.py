"""Rebuild private execution archive outside the public directory."""
from common59 import *
import zipfile,hashlib
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
dest=HERE.parent/'Perseo_ET59-62B_Eseguiti.zip'
files=sorted(TMP.glob('*_orders.csv.gz'))+sorted(OUT.glob('*aliases_*.csv'))
assert len(files)==12
with zipfile.ZipFile(dest,'w') as z:
    for f in files:
        i=zipfile.ZipInfo(f.name,(2026,12,16,0,0,0))
        i.create_system=3
        z.writestr(i,f.read_bytes())
with zipfile.ZipFile(dest) as z:
    assert z.testzip() is None
    for f in files:assert z.read(f.name)==f.read_bytes()
lines=[digest(dest)+'  '+dest.name]+[digest(f)+'  '+str(f.relative_to(HERE)) for f in files]
print('\n'.join(lines))
