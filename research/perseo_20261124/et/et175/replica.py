"""Lanciare dalla radice estratta del pacchetto con Python 3.12. Riproduzione delle prove storiche."""
import sys,os,zipfile,subprocess,hashlib
from pathlib import Path
assert __debug__, 'Servono i controlli assert'
D=Path('et175')
def check(name):
    lines=(D/name).read_text().splitlines()
    for line in lines:
        sha,p=line.split('  ',1)
        if hashlib.sha256(Path(p).read_bytes()).hexdigest()!=sha:raise ValueError(p)
    print(name,len(lines),'verificati',flush=True)
def cmd(*args):
    print(*args,flush=True)
    subprocess.run([sys.executable,*args],check=True)
if __name__=='__main__':
    os.environ.update(OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1',OMP_NUM_THREADS='1',PYTHONDONTWRITEBYTECODE='1')
    check('inputs.sha256')
    with zipfile.ZipFile('private/ETF/Perseo_Q_Ricerca_20261213.zip') as archive:
        for name in archive.namelist():
            if not name.endswith('/'):archive.extract(name,'q172')
    cmd('et175/freeze.py');check('frozen.sha256')
    cmd('et175/match.py');check('match.sha256')
    cmd('et175/local.py')
    for m in ['USA','EU','TR']:cmd('et175/account.py',m)
    for n in ('infer','contrast','concentration','check'):cmd('et175/'+n+'.py')
    check('outputs.sha256')
