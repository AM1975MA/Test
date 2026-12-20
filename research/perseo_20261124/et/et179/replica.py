"""Replica privata. Prima estrarre Perseo_ET179.zip e lanciare dalla radice con Python 3.12."""
from pathlib import Path
import zipfile,subprocess,sys,os
from concurrent.futures import ThreadPoolExecutor
os.environ.update(OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1',OMP_NUM_THREADS='1',PYTHONDONTWRITEBYTECODE='1')
from shared import check,M,D
def extract(src,base):
    with zipfile.ZipFile(src) as z:
        for p in z.namelist():
            assert not Path(p).is_absolute() and '..' not in Path(p).parts
            if not p.endswith('/'):z.extract(p,base)
def cmd(file,*args):
    subprocess.run([sys.executable,'et179/'+file+'.py',*args],check=True)
if __name__=='__main__':
    if not __debug__:raise ValueError('Attivare gli assert')
    check(D/'inputs.sha256')
    extract('private/ETF/Perseo_ET174.zip','.')
    for file in ('inputs','audit-inputs','frozen','balance','outputs'):check('et174/'+file+'.sha256')
    extract('private/ETF/Perseo_Q_Ricerca_20261213.zip','q172')
    cmd('lock');check(D/'frozen.sha256')
    cmd('metrics')
    with ThreadPoolExecutor(3) as pool:list(pool.map(lambda m:cmd('account',m),M))
    for f in ('check','infer','test_input'):cmd(f)
    check(D/'outputs.sha256')
    print(len((D/'outputs.sha256').read_text().splitlines()),'risultati verificati per impronta')
