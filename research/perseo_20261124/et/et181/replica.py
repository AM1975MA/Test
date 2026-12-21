"""Replica isolata di ET181. L'archivio privato originale ET12 alimenta i piani congelati di ET180."""
import sys,os,zipfile,hashlib,subprocess,tempfile,shutil
from pathlib import Path
H=Path(__file__).resolve().parent
def check(root,manifest):
    for line in (H/manifest).read_text().splitlines():
        sha,name=line.split(maxsplit=1)
        with (root/name).open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==sha,name
if __name__=='__main__':
    if not __debug__ or os.environ.get('PYTHONOPTIMIZE'):raise SystemExit('Riattivare le asserzioni')
    if sys.argv[1:]==['--verifica']:
        for name in ['input_completi.sha256','risultati.sha256','congelato.sha256','bloccato_F.sha256']:check(H,name)
        print('Impronte OK')
        sys.exit()
    parent=Path(sys.argv[1]) if len(sys.argv)>1 else H.parent/'private/ETF'
    with tempfile.TemporaryDirectory() as work:
        root=Path(work);d=root/'et181';d.mkdir()
        for f in H.iterdir():
            if f.suffix in ('.md','.py','.sha256'):shutil.copy2(f,d)
        for l in (H/'input_completi.sha256').read_text().splitlines():
            _,n=l.split(maxsplit=1)
            file=(d/n).resolve()
            assert file.is_relative_to(root.resolve())
            file.parent.mkdir(exist_ok=True,parents=True)
            source=(parent/file.name) if file.suffix=='.zip' else (H/n)
            shutil.copyfile(source,file)
        check(d,'input_completi.sha256')
        with zipfile.ZipFile(root/'private/ETF/Perseo_ET12_ET14_Ricerca.zip') as archive:
            for n in archive.namelist():
                if n.startswith('et12/'):
                    assert (root/n).resolve().is_relative_to(root.resolve())
                    archive.extract(n,root)
        for mod in 'base coppie stime simula valuta sensibilita diagnosi verdetto'.split():
            print('Avvio',mod,flush=True)
            subprocess.run([sys.executable,d/(mod+'.py')],cwd=root,check=True,env=dict(os.environ,OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1',OMP_NUM_THREADS='1',PYTHONDONTWRITEBYTECODE='1'))
        check(d,'risultati.sha256')
        print('Tutti i risultati di ET181 coincidono')
