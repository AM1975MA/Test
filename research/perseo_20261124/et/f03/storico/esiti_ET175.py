"""Confronta le impronte delle 64 uscite rigenerate con il manifesto di origine."""
from pathlib import Path
import hashlib,sys,csv,zipfile
w=csv.writer(sys.stdout,lineterminator='\n');w.writerow(['file','byte','sha256','coincidente'])
root=Path(sys.argv[2])
with zipfile.ZipFile(sys.argv[1]) as z:
 items=z.read('et175/outputs.sha256').decode().splitlines();assert len(items)==64
 for line in items:
  sig,p=line.split('  ',1);raw=(root/p).read_bytes();h=hashlib.sha256(raw).hexdigest()
  w.writerow([p,len(raw),h,int(sig==h)])
  assert sig==h
