"""Lanciare dalla radice estratta del pacchetto con Python 3.12. Riproduzione delle prove storiche."""
import sys,os,zipfile,subprocess,hashlib
from pathlib import Path
assert __debug__, 'Servono i controlli assert'
D=Path('et177')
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
    check('controls.sha256')
    cmd('et177/freeze.py');check('frozen.sha256')
    cmd('et177/relative.py');check('frozenF.sha256')
    from concurrent.futures import ThreadPoolExecutor
    def run_one(m):
        cmd('et177/prefix.py',m)
        for stage in ['full','alone','omit']:cmd('et177/account.py',m,stage)
    with ThreadPoolExecutor(3) as pool:list(pool.map(run_one,['USA','EU','TR']))
    for n in ('local','check','infer'):cmd('et177/'+n+'.py')
    check('outputs.sha256')
    cmd('et177/split.py');check('outputsG.sha256')
