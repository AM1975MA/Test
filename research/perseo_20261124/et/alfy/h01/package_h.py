from pathlib import Path
import shutil,hashlib,zipfile
import gate_h
import json
dest=Path('/mnt/data')
Path('results/gate01H.json').write_text(json.dumps(gate_h.state(),indent=2)+'\n')
files=sorted(p for d in [Path('.'),Path('results'),Path('private')] for p in d.iterdir() if p.is_file() and p.suffix in ['.md','.py','.csv','.json','.txt','.html','.parquet'] and p.name!='SHA256.txt')
assert all(not (dest/f).exists() for f in ['Alfy_01H.zip','Alfy_Ordini.csv','Alfy_Ordini.html','Alfy_ETF.csv'])
with zipfile.ZipFile(dest/'Alfy_01H.zip','x',zipfile.ZIP_DEFLATED,compresslevel=5) as z:
    hashes=[]
    for f in files:
        hashes.append(hashlib.sha256(f.read_bytes()).hexdigest()+'  '+str(f))
        z.write(f)
    z.writestr('SHA256.txt','\n'.join(hashes)+'\n')
with zipfile.ZipFile(dest/'Alfy_01H.zip') as z:
    assert z.testzip() is None
    z.extractall('/tmp/h1_delivery')
for src,target in [('private/Alfy_Ordini.html','Alfy_Ordini.html'),('results/Alfy_Ordini.csv','Alfy_Ordini.csv'),('private/instruments.csv','Alfy_ETF.csv')]:
    shutil.copyfile(src,dest/target)
    assert (dest/target).read_bytes()==Path(src).read_bytes()
print(len(files),'items')
