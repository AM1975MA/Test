"""Pacchetto con risposte e risultati privati. Esclude directory di test e link alle basi."""
from pathlib import Path
import zipfile,hashlib
B=Path('W18');P=B/'privato'
def members():
 for p in sorted(B.rglob('*')):
  if p.is_symlink() or not p.is_file() or p.name=='archivi.sha256':continue
  if set(p.parts)&{'__pycache__','prova','parziale'}:continue
  if p.name in ['DE000A0Q4R85','DE000A2QP372','DE000A2QP372&quotesCount','query1.finance.yahoo.com','query2.finance.yahoo.com','stooq.com','validazione_html.py']:continue
  if p.name.endswith('.log') and p.parent==B:continue
  yield p
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
files=list(members())
with open(B/'privati.sha256','w') as f:
 for p in files:
  if p.is_relative_to(P) and (p.suffix in ['.json','.lookup','.gz','.txt','.pdf'] or p.name in ['schede.jsonl','extra.jsonl','linee.jsonl']):print(sha(p),' '+str(p),file=f)
with open(B/'esiti.sha256','w') as f:
 for p in sorted(B.glob('*.csv')):print(sha(p),' '+str(p),file=f)
with open(P/'integrita.sha256','w') as f:
 for p in files:
  if p.is_relative_to(P) and p.name!='integrita.sha256':print(sha(p),' '+str(p),file=f)
target=Path('/mnt/data/Perseo_W18.zip')
with zipfile.ZipFile(target,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=5) as z:
 for p in members():z.write(p)
 for p in Path('/mnt/data').glob('Perseo_W18_*.png'):z.write(p, 'Figure/'+p.name)
 z.write('/mnt/data/Perseo_W18_grafici.pdf','Figure/Perseo_W18_grafici.pdf')
with zipfile.ZipFile(target) as z:
 assert z.testzip() is None
 assert all('prova/' not in k and 'parziale/' not in k for k in z.namelist())
 print(len(z.namelist()),target.stat().st_size,sha(target))
