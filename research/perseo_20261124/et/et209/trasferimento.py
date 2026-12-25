"""Riutilizza i sorgenti TR in due cartelle distinte. Solo scenario base."""
from pathlib import Path
import subprocess,sys,os
root=Path('et209')
for m in ['USA','EU']:
 out=root/m;out.mkdir(exist_ok=True)
 def make(f):
  s=(root/f).read_text().replace("Path('et209')",f"Path('et209/{m}')").replace("m='TR'",f"m='{m}'").replace('TR.npz',m+'.npz').replace('_TR.',f'_{m}.')
  s=s.replace("for sc in ['base','costi','ritardo','insieme','stress']:","for sc in ['base']:").replace("W03 R su 5 scenari","W03 R base")
  s=s.replace("Pool(5)","Pool(4)")
  (out/f).write_text(s)
 for f in ['selezione.py','motore.py','conti.py']:make(f)
 for f in ['selezione.py','conti.py']:
  print(m,f,flush=True)
  subprocess.run([sys.executable,'-u',str(out/f)],check=True)
