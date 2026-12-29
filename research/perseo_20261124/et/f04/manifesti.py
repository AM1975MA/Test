"""Nuova verifica delle voci con esito diverso da identico in impronte_locali.csv."""
from pathlib import Path
import csv,hashlib,sys,zipfile,functools
root=Path(sys.argv[1]);out=Path(sys.argv[2])
def code(f):return hashlib.file_digest(f,'sha256').hexdigest()
@functools.lru_cache(None)
def sha(file):
    with file.open('rb') as f:return code(f)
files={}
for p in root.rglob('*.zip'):
    if p.is_file():files.setdefault(p.name,[]).append(p)
data=list(csv.DictReader(open(root/'audit/out/impronte_locali.csv')))
diff=[]
for r in data:
    if r['stato']=='identico':continue
    dest=r['riferimento'];nm=Path(dest).name
    if nm.endswith('.zip'):candidates=files.get(nm,[])
    elif r['serie']=='W35':candidates=[root/'tmp04/prova35'/dest]
    elif r['serie']=='W26':
        candidates=[]
        with zipfile.ZipFile(root/'priv04/ETF/Perseo_W26.zip') as f:actual=hashlib.sha256(f.read(nm)).hexdigest()
    else:candidates=[root/'tmp04/r'/dest]
    if r['serie']!='W26' or nm.endswith('.zip'):
        hs=[sha(q) for q in candidates if q.is_file()]
        actual=r['impronta_attesa'] if r['impronta_attesa'] in hs else (hs[0] if hs else '')
    status='identico' if actual==r['impronta_attesa'] else 'alternativo' if actual else 'assente'
    diff.append([r['serie'],r['manifesto'],r['riga'],nm,r['stato'],r['impronta_attesa'],actual,status])
assert len(diff)==483
with out.open('w') as f:
    w=csv.writer(f);w.writerow('scheda manifesto riga nome stato_origine attesa verificata stato'.split());w.writerows(diff)
print('assenti',sorted(set(r[3] for r in diff if r[-1]=='assente')))
print('diversi',sorted(set(r[3] for r in diff if r[-1]=='alternativo')))
