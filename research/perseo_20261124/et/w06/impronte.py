"""Impronte del contenuto. Ignora metadati gzip e byte inutilizzati tra i campi C++."""
from pathlib import Path
import numpy as np,gzip,hashlib,sys
def digest(f):
 if f.suffix=='.gz':return hashlib.sha256(gzip.decompress(f.read_bytes())).hexdigest()
 if f.suffix!='.npz':return hashlib.sha256(f.read_bytes()).hexdigest()
 z=np.load(f)
 h=hashlib.sha256()
 for k in sorted(z.files):
  a=z[k]
  h.update(str((k,a.shape,a.dtype)).encode())
  for j in a.dtype.names or [None]:
   v=a[j] if j else a
   h.update(v.tobytes())
 return h.hexdigest()
def result(p):
 files=sorted(f for f in p.iterdir() if f.suffix in ('.csv','.npy','.npz','.gz'))
 return ''.join(f'{digest(f)}  {f.name}\n' for f in files)
v=result(Path('W06'))
if len(sys.argv)>1:
 assert result(Path(sys.argv[1]))==v
 print(len(v.splitlines()),'file numerici coincidenti')
else:print(v,end='')
