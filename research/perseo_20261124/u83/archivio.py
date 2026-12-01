"""Lossless archive of CSV contents with deduplication and per-table compression dictionaries."""
import argparse
import csv
from contextlib import contextmanager
import shutil
import gzip
import hashlib
from pathlib import Path
import tempfile
import zipfile
import zstandard as zstd

def digest(data):
    return hashlib.sha256(data).hexdigest()

def content(path):
    return gzip.decompress(path.read_bytes()) if path.suffix==".gz" else path.read_bytes()

def make(work,dest):
    usable=[p for p in work.glob("*/*/*/*") if p.is_dir() and (p/"CHECK.csv").exists()]
    assert len(usable)==91,len(usable)
    items=sorted((f for folder in usable for f in folder.iterdir() if f.is_file()),
                 key=lambda f:(f.name,f.parent.name,f.parent.parent.parent.name,f.parts[-5]!="full",str(f)))
    refs={};known={};manifest=[]
    with zipfile.ZipFile(dest/"REPLAY.zip","w") as archive:
        for path in items:
            data=content(path);sha=digest(data);root=path.relative_to(work)
            if sha not in known:
                base=""; packed=zstd.ZstdCompressor(level=7).compress(data)
                key=(path.name,path.parent.name)
                if key in refs:
                    prev_sha,prev=refs[key]
                    trial=zstd.ZstdCompressor(level=7,dict_data=zstd.ZstdCompressionDict(prev,dict_type=zstd.DICT_TYPE_RAWCONTENT)).compress(data)
                    if len(trial)<len(packed):
                        packed,base=trial,prev_sha
                known[sha]=base
                if data:
                    refs[key]=(sha,data)
                archive.writestr(sha,packed)
            manifest.append(dict(path=root.as_posix(),sha256_csv=sha,dictionary=known[sha],size_csv=len(data)))
    with (dest/"INVENTARIO.csv").open("w") as f:
        writer=csv.DictWriter(f,fieldnames=manifest[0],lineterminator="\n");writer.writeheader();writer.writerows(manifest)
    return len(items),len(known)

@contextmanager
def archive_reader(src):
    whole=src/"REPLAY.zip"
    if whole.exists():
        with zipfile.ZipFile(whole) as archive:yield archive
    else:
        with tempfile.TemporaryFile() as merged:
            for part in sorted((src/"archivio").glob("replay.*")):
                with part.open("rb") as stream:shutil.copyfileobj(stream,merged)
            merged.seek(0)
            with zipfile.ZipFile(merged) as archive:yield archive

def unpack(src,out=None):
    if out:out.mkdir(exist_ok=True,parents=True)
    with (src/"INVENTARIO.csv").open() as f: rows=list(csv.DictReader(f))
    # Parents appear earlier in the inventory than every entry that uses them.
    with tempfile.TemporaryDirectory() as temp,archive_reader(src) as archive:
        scratch=Path(temp)
        for row in rows:
            sha=row["sha256_csv"];path=scratch/sha
            if not path.exists():
                base=row["dictionary"]
                dictionary=zstd.ZstdCompressionDict((scratch/base).read_bytes(),dict_type=zstd.DICT_TYPE_RAWCONTENT) if base else None
                data=zstd.ZstdDecompressor(dict_data=dictionary).decompress(archive.read(sha))
                assert digest(data)==sha and len(data)==int(row["size_csv"])
                path.write_bytes(data)
            if out:
                target=out/row["path"];target.parent.mkdir(exist_ok=True,parents=True)
                if target.exists() and digest(content(target))!=sha:
                    raise FileExistsError(target)
                if not target.exists():
                    data=path.read_bytes()
                    target.write_bytes(gzip.compress(data,mtime=0) if target.suffix==".gz" else data)
    return len(rows)

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("mode",choices=("pack","verify","restore"));p.add_argument("src",type=Path);p.add_argument("dest",type=Path,nargs="?")
    a=p.parse_args()
    if a.mode=="pack":print(make(a.src,a.dest))
    else:print(unpack(a.src,a.dest if a.mode=="restore" else None))
