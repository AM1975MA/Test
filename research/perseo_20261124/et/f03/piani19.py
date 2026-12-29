from pathlib import Path
from zipfile import ZipFile
from hashlib import sha256
import json,re
with ZipFile('matrici.zip') as m:
 n=0
 for k,v in json.loads(m.read('indice.json')).items():
  if not re.fullmatch('piani/(FULL|[01][0-9][AB])/(EU|USA|TR)_B.npz',k):continue
  p=Path('W19/privato')/k
  p.parent.mkdir(parents=True,exist_ok=True)
  with ZipFile(p,'w') as zp:
   for s in ['I','D','D_mode','NO_CLUSTER','NO_CLUSTER_mode']:
    j=s+'.npy';x=m.read(v[j]);assert sha256(x).hexdigest()==v[j];zp.writestr(j,x)
  n+=1
 print(n);assert n==93
