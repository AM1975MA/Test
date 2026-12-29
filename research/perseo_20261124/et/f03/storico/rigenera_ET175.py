"""Rigenera in una nuova directory solo dopo la verifica della copia privata.
Uso: python rigenera_ET175.py Perseo_ET175.zip ricostruzione
Il comando deve essere eseguito in un ambiente isolato e con codice controllato.
"""
import hashlib,sys,zipfile,subprocess
from pathlib import Path
src=Path(sys.argv[1]);dst=Path(sys.argv[2])
with src.open('rb') as f:
 assert hashlib.file_digest(f,'sha256').hexdigest()=='4ecb53826b65a6bb8fe2c7484484d7f36e4c401cb56332b5a83967477e0603fc'
assert __debug__
dst.mkdir(exist_ok=False)
with zipfile.ZipFile(src) as z:
 for name in z.namelist():
  assert not Path(name).is_absolute() and '..' not in Path(name).parts
 z.extractall(dst)
# Non lasciare in posizione la tabella difettosa né gli altri output originali.
for name in ['outputs','frozen','match']:
 for line in (dst/'et175'/(name+'.sha256')).read_text().splitlines():
  _,p=line.split('  ',1)
  if p.startswith('et175/') and (p.endswith('.csv') or p.endswith('.gz')):(dst/p).unlink(missing_ok=True)
subprocess.run([sys.executable,'et175/replica.py'],cwd=dst,check=True)
