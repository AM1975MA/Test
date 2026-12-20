"""Seconda verifica, indipendente dalle 65 uscite congelate."""
import os,subprocess,sys,hashlib
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
os.environ.update(OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1',OMP_NUM_THREADS='1',PYTHONDONTWRITEBYTECODE='1')
def cmd(*args):subprocess.run([sys.executable,'et178/engine_prefix.py',*args],check=True)
if __name__=='__main__':
    with ThreadPoolExecutor(3) as pool:list(pool.map(cmd,['USA','EU','TR']))
    cmd()
    for line in Path('et178/extra.sha256').read_text().splitlines():
        sha,p=line.split('  ',1)
        if hashlib.sha256(Path(p).read_bytes()).hexdigest()!=sha:raise ValueError(p)
    print('Controlli tecnici replicati')
