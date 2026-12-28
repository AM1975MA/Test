from pathlib import Path
import hashlib,zipfile,json
p=Path('W19/privato')
with zipfile.ZipFile(p/'matrici.zip') as ar:
 for name,rows in json.loads(ar.read('indice.json')).items():
  if not (name.startswith(('ris/','piani/')) and name.endswith(('_B.npz','s11_B.npy'))):continue
  path=p/name
  assert path.resolve().is_relative_to(p.resolve())
  path.parent.mkdir(parents=True,exist_ok=True)
  def get(h):
   b=ar.read(h)
   assert hashlib.sha256(b).hexdigest()==h
   return b
  if name.endswith('.npy'):path.write_bytes(get(rows['']))
  else:
   with zipfile.ZipFile(path,'w') as dst:
    for fn,h in rows.items():dst.writestr(fn,get(h))
