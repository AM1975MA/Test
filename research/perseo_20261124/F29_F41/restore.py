"""Reassemble large files from their binary parts, checking SHA-256 before use."""
from pathlib import Path
import hashlib,json,os,tempfile
root=Path(__file__).resolve().parent
def digest(p):
    with p.open('rb') as src:return hashlib.file_digest(src,'sha256').hexdigest()
def restore():
    manifest=json.loads((root/'PARTS.json').read_text())
    for name,spec in manifest.items():
        dest=root/name
        if not dest.resolve().is_relative_to(root):raise ValueError(name)
        if dest.exists():
            if digest(dest)!=spec['sha256']:raise RuntimeError('File modificato, non sovrascritto '+name)
            continue
        dest.parent.mkdir(parents=True,exist_ok=True)
        with tempfile.NamedTemporaryFile(dir=dest.parent,delete=False) as dst:
            tmp=Path(dst.name)
            for path in spec['parts']:
                part=root/path
                if not part.resolve().is_relative_to(root):raise ValueError(path)
                dst.write(part.read_bytes())
        if digest(tmp)!=spec['sha256'] or tmp.stat().st_size!=spec['size']:
            tmp.unlink();raise RuntimeError('SHA-256 errato '+name)
        tmp.rename(dest)
        print(name, 'OK')
if __name__=='__main__':restore()
