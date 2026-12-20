"""Lanciare dalla radice estratta del pacchetto con Python 3.12. Riproduzione delle prove storiche."""
import sys,os,zipfile,subprocess,hashlib
from pathlib import Path
assert __debug__, 'Servono i controlli assert'
D=Path('et174')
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
    check('inputs.sha256');check('audit-inputs.sha256')
    with zipfile.ZipFile('private/ETF/Perseo_Q_Ricerca_20261213.zip') as arc:
        for name in arc.namelist():
            if not name.endswith('/'):
                arc.extract(name,'q172')
    cmd('et174/freeze.py');check('frozen.sha256')
    cmd('et174/balance.py');check('balance.sha256')
    cmd('et174/verify130.py')
    cmd('et174/local.py')
    for m in ['USA','EU','TR']:
        cmd('et174/account.py',m)
        cmd('et174/account.py',m,'F')
    cmd('et174/infer.py');cmd('et174/measure_f.py');cmd('et174/check.py')
    check('outputs.sha256')
