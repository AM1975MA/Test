"""Eseguire da una copia di lavoro, python et180/replica.py [cartella_archivio]."""
from pathlib import Path
import tempfile,hashlib,zipfile,subprocess,sys,os,shutil
H=Path(__file__).resolve().parent
def check(path,manifest):
    for line in (H/manifest).read_text().splitlines():
        sha,name=line.split(maxsplit=1)
        with open(path/name,'rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==sha,name
if __name__=='__main__':
    if not __debug__ or os.environ.get('PYTHONOPTIMIZE'):raise SystemExit('Servono le asserzioni')
    if sys.argv[1:]==['--verifica']:
        check(H,'risultati.sha256');check(H,'inputs.sha256');check(H,'congelato.sha256')
        print('Impronte del fascicolo OK')
        sys.exit()
    folder=Path(sys.argv[1]) if len(sys.argv)>1 else H.parent/'private/ETF'
    with tempfile.TemporaryDirectory() as work:
        root=Path(work);d=root/'et180';d.mkdir()
        (root/'et28').mkdir();(root/'private/ETF').mkdir(parents=True)
        for f in H.iterdir():
            if f.suffix in ('.py','.html','.md','.sha256') or f.name=='layer.csv':shutil.copy2(f,d)
        shutil.copy2(H.parent/'et28/core.py',root/'et28')
        zname='Perseo_ET12_ET14_Ricerca.zip'
        shutil.copy2(folder/zname,root/'private/ETF')
        check(d,'inputs.sha256')
        with zipfile.ZipFile(root/'private/ETF'/zname) as z:
            for n in z.namelist():
                if n.startswith('et12/'):
                    assert (root/n).resolve().is_relative_to(root.resolve())
                    z.extract(n,root)
        for mod in 'strategie parita conti valuta estendi frontiera attribuisci precisione rapporto'.split():
            print('Avvio',mod,flush=True)
            subprocess.run([sys.executable,d/(mod+'.py')],cwd=root,check=True,env=dict(os.environ,OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1',OMP_NUM_THREADS='1',PYTHONDONTWRITEBYTECODE='1'))
        check(d,'risultati.sha256')
        print('Tutti i risultati conformi')
