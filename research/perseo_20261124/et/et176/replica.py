"""Lanciare dalla radice estratta del pacchetto con Python 3.12. Riproduzione delle prove storiche."""
import sys,os,zipfile,subprocess,hashlib
from pathlib import Path
assert __debug__, 'Servono i controlli assert'
D=Path('et176')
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
    cmd('et176/freeze.py')
    a=(D/'windows.csv').read_text().splitlines()
    ix=[*range(10),14,15,16]
    (D/'signals.csv').write_bytes(('\n'.join(','.join(line.split(',')[j] for j in ix) for line in a)+'\n').encode())
    check('frozen.sha256')
    from concurrent.futures import ThreadPoolExecutor
    for stage in ['full','omit']:
        with ThreadPoolExecutor(3) as pool:
            list(pool.map(lambda m:cmd('et176/account.py',m,stage),['USA','EU','TR']))
    for n in ('local','infer','check'):cmd('et176/'+n+'.py')
    check('outputs.sha256')
