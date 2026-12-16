"""Reproduce the study using the authorized archives outside Git."""
import os, sys, shutil, hashlib, subprocess, zipfile, tempfile
from pathlib import Path
HOME=Path(__file__).resolve().parent
ET=HOME.parent
def check(p,h):
    with p.open('rb') as f:
        if hashlib.file_digest(f,'sha256').hexdigest()!=h:raise ValueError(p.name)
def verify(p):
    for line in p.read_text().splitlines():
        h,name=line.split(None,1)
        check(p.parent/name,h)
def prepare(folder,root):
    verify(HOME/'inputs.sha256')
    nr=0
    for line in (ET/'et55/inputs.sha256').read_text().splitlines():
        h,p=line.split()
        name=Path(p).name
        if not name.startswith(('Perseo_ET12_', 'Perseo_ET20_', 'Perseo_Q_')):continue
        f=folder/name
        check(f,h)
        nr+=1
        with zipfile.ZipFile(f) as z:
            for a in z.namelist():
                if a.startswith(('et12/','et20/dati/')) or a in ('sviluppo/risultati/t00_rosa.csv','studio/risultati/p01_caratteristiche.csv.gz'):
                    if not (root/a).resolve().is_relative_to(root):raise ValueError(a)
                    z.extract(a,root)
    assert nr==3
    k=root/'et28'
    k.mkdir(exist_ok=True)
    for name in ['core.py','diversi.py']:shutil.copyfile(ET/'et28'/name,k/name)
    print('3 verified private archives and ET28 engine ready',flush=True)
def main():
    if not __debug__ or os.environ.get('PYTHONOPTIMIZE'):
        raise RuntimeError('Please enable assertions')
    if len(sys.argv)!=2:raise SystemExit('python replica.py /path/to/authorized/archives')
    with tempfile.TemporaryDirectory() as work:
        root=Path(work).resolve()
        prepare(Path(sys.argv[1]).resolve(strict=True),root)
        env=dict(os.environ,AD02_ROOT=str(root),PYTHONDONTWRITEBYTECODE='1',
                 OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1',OMP_NUM_THREADS='1')
        for script in ('plans','accounts','evaluate','economics','frontier','validate','figures'):
            print('Executing',script,flush=True)
            subprocess.run([sys.executable,str(HOME/(script+'.py'))],check=True,cwd=HOME,env=env)
    verify(HOME/'outputs.sha256')
    print('All checksums match',flush=True)
if __name__=='__main__':main()
