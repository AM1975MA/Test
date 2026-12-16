"""Run from et/ad05 with the directory holding Perseo_ET12_ET14_Ricerca.zip."""
import hashlib, os, sys, shutil, tempfile, subprocess, zipfile
from pathlib import Path
HERE=Path(__file__).resolve().parent
def check(manifest):
    for line in (HERE/manifest).read_text().splitlines():
        h,f=line.split(maxsplit=1)
        assert hashlib.file_digest(open(HERE/f,'rb'),'sha256').hexdigest()==h,f
def prepare(src,root):
    check('inputs.sha256')
    name='Perseo_ET12_ET14_Ricerca.zip'
    digest,= [l.split()[0] for l in (HERE/'../et55/inputs.sha256').read_text().splitlines() if l.endswith('/'+name)]
    assert hashlib.file_digest(open(src/name,'rb'),'sha256').hexdigest()==digest
    with zipfile.ZipFile(src/name) as z:
        for p in z.namelist():
            if p.startswith('et12/'):
                assert (root/p).resolve().is_relative_to(root.resolve())
                z.extract(p,root)
    for d,mods in [('et28','core apprendi diversi testk'),('et35','common')]:
        (root/d).mkdir(exist_ok=True)
        for mod in mods.split(): shutil.copy(HERE.parent/d/(mod+'.py'),root/d)
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as work:
        prepare(Path(sys.argv[1]),Path(work))
        env=dict(os.environ,AD05_ROOT=work,PYTHONDONTWRITEBYTECODE="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1",OMP_NUM_THREADS="1")
        for script in ('panel','forecast','accounts','reentry_signals','reentry_accounts','score','distance','verify','detail'):
            subprocess.run([sys.executable,script+'.py'],cwd=HERE,env=env,check=True)
        check('results.sha256')
        print('AD05 OK')
