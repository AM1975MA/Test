"""Restore verified Perseo inputs in a private ET checkout. No network."""
from pathlib import Path
import hashlib,sys,zipfile,shutil
root=Path(__file__).resolve().parents[1]
src=Path(sys.argv[1]).resolve()
for line in (root/'et55/inputs.sha256').read_text().splitlines():
    digest,name=line.split('  ',1)
    f=src/Path(name).name
    assert hashlib.file_digest(f.open('rb'),'sha256').hexdigest()==digest
    local=root/name
    local.parent.mkdir(exist_ok=True,parents=True)
    if not local.exists():local.symlink_to(f)
    assert hashlib.file_digest(local.open('rb'),'sha256').hexdigest()==digest
    dst=root
    if f.name.startswith('Perseo_M'):dst=root/'deps'/f.name[7:9]
    if f.name.startswith('Perseo_ET46-54'):dst=root/'et46'
    with zipfile.ZipFile(f) as z:
        for i in z.infolist():
            if i.is_dir():continue
            if 'Perseo_Q_' in f.name and not i.filename.startswith(('inputs/','sviluppo/','next/','prova/','studio/','strategia/')):continue
            if dst.name=='et46' and not i.filename.startswith('out/'):continue
            p=dst/i.filename
            assert p.resolve().is_relative_to(root)
            if p.exists():
                assert p.read_bytes()==z.read(i),p
            else:
                p.parent.mkdir(parents=True,exist_ok=True)
                with z.open(i) as a,p.open('xb') as b:shutil.copyfileobj(a,b)
    print(f.name,'OK')
