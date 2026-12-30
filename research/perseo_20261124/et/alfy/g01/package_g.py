from pathlib import Path
import hashlib,shutil,zipfile,os
root=Path('/mnt/data')
root.mkdir(exist_ok=True,parents=True)
files=[p for d in (Path('.'),Path('results'),Path('private'),Path('frozen'))
       for p in d.iterdir() if p.is_file() and p.suffix in ('.md','.py','.csv','.json','.txt','.png','.parquet','.npz') and p.name!='SHA256.txt']
for tag in ['validation','outcomes','build','review']:
    q=list(Path('private').glob('[0-9]*/*_'+tag+'.*'))
    assert len(q)==15,(tag,len(q))
    files+=q
assert len(set(files))==len(files)
assert sum(p.stat().st_size for p in files)<510_000_000
dest=root/'Alfy_01G.zip'
shutil.copyfile('private/Alfy_ADV21.png',root/'Alfy_ADV21.png')
shutil.copyfile('results/comparison.csv',root/'Alfy_ADV21.csv')
with zipfile.ZipFile(dest,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=2) as z:
    hashes=[]
    for f in sorted(files):
        with f.open('rb') as u:hashes.append(hashlib.file_digest(u,'sha256').hexdigest()+'  '+str(f))
        z.write(f,compress_type=zipfile.ZIP_STORED if f.suffix=='.parquet' else zipfile.ZIP_DEFLATED)
    z.writestr('SHA256.txt','\n'.join(hashes)+'\n')
with zipfile.ZipFile(dest) as z:
    assert z.testzip() is None
    print(len(z.namelist()),dest.stat().st_size)
    z.extractall('/tmp/validate_g')
