"""Archivio con deduplicazione delle matrici. python W19/archivio.py estrai"""
from pathlib import Path
import hashlib,json,sys,zipfile,os
W=Path(__file__).resolve().parent
P=W/'privato'
archive=P/'matrici.zip'
def build():
 catalog={};seen=set()
 with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=5,allowZip64=True) as blob:
  for path in sorted([p for k in ('ris','isolato','piani') for p in (P/k).glob('*/*') if p.suffix in ('.npy','.npz')]):
   f=str(path.relative_to(P));catalog[f]={}
   def store(k,raw):
    key=hashlib.sha256(raw).hexdigest()
    if key not in seen:blob.writestr(key,raw);seen.add(key)
    catalog[f][k]=key
   if path.suffix=='.npy':store('',path.read_bytes())
   else:
    with zipfile.ZipFile(path) as src:
     for k in src.namelist():store(k,src.read(k))
  blob.writestr('indice.json',json.dumps(catalog,separators=(',',':')))
 print(len(catalog),'archivi,',len(seen),'matrici distinte')
def check(extract):
 with zipfile.ZipFile(archive) as blob:
  catalog=json.loads(blob.read('indice.json'));verified=set()
  for f,items in catalog.items():
   path=P/f;assert path.resolve().is_relative_to(P.resolve())
   def read(k):
    key=items[k];data=blob.read(key)
    assert hashlib.sha256(data).hexdigest()==key
    verified.add(key);return data
   if extract and not path.exists():
    path.parent.mkdir(parents=True,exist_ok=True)
    if f.endswith('.npy'):path.write_bytes(read(''))
    else:
     with zipfile.ZipFile(path,'x',compression=zipfile.ZIP_DEFLATED) as out:
      for k in items:out.writestr(k,read(k))
   elif path.exists():
    if f.endswith('.npy'):assert read('')==path.read_bytes()
    else:
     with zipfile.ZipFile(path) as old:
      assert set(old.namelist())==set(items)
      for k in items:assert old.read(k)==read(k)
   else:
    for k in items:
     if items[k] not in verified:read(k)
  assert len(verified)+1==len(blob.namelist())
 print('Verifica completa',len(catalog),len(verified))
if __name__=='__main__':
 assert __debug__
 if sys.argv[1]=='crea':build()
 check(sys.argv[1]=='estrai')

