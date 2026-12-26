"""Eseguire da W08/stati in una nuova cartella con gli archivi privati in archives."""
import hashlib, json,subprocess,shutil
from zipfile import ZipFile
from pathlib import Path
def one(name): 
    f,=Path('archives').rglob(name)
    return f
def digest(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
for row in Path('fonti.sha256').read_text().splitlines():
    sha,name=row.split('  ',1)
    assert digest(Path(name))==sha,name
for n in [45,46]:
    with ZipFile(one('PERSEO_U'+str(n)+'_*.zip')) as z:z.extractall('.')
for r in json.loads(Path('u45_panieri/INPUT_SHA256.json').read_text()):
    a=one(r['name'])
    assert digest(a)==r['sha256']
    with ZipFile(a) as z:z.extractall('review_src')
# Il bundle incrementale non contiene la base dell'intero repository. Il sottoalbero di ricerca è completo.
root=Path('review_src');repo=root/'checkpoint';out=repo/'research/perseo_20261124'
out.mkdir(parents=True,exist_ok=True)
def git(*args,**kw):return subprocess.run(['git',*args],cwd=repo,**kw)
git('init','-q',check=True)
with next(root.glob('*.bundle')).open('rb',buffering=0) as fp:
    while fp.readline()!=b'\n':pass
    offset=fp.tell();fp.seek(offset,0)
    # Il pack include delta estranei al sottoalbero. Il controllo completo avviene con git archive.
    git('unpack-objects','-r','-q',stdin=fp)
with (root/'storia.tar').open('wb') as fp:
    git('archive','76d61ad772483935661b7729c5f24f611e5ddcb8',stdout=fp,check=True)
subprocess.run(['tar','xf',root/'storia.tar','-C',out],check=True)
assert digest(root/'RAPPORTO_PERSEO_U27.md')==digest(out/'u27/RAPPORTO_PERSEO_U27.md')
shutil.copytree(root/'u30_reentry',out/'u30_reentry',dirs_exist_ok=True)
for p in ('priv','tail'):Path(p).mkdir(exist_ok=True)
