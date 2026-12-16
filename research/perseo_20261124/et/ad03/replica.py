"""AD03. Launch the frozen D2 code in an isolated tree with checked inputs."""
from pathlib import Path
import tempfile, os, sys, shutil, subprocess, importlib.util
HERE=Path(__file__).resolve().parent
ET=HERE.parent
spec=importlib.util.spec_from_file_location('archive_setup',ET/'ad02/replica.py')
archive=importlib.util.module_from_spec(spec)
spec.loader.exec_module(archive)
def prepare(folder,root):
    archive.verify(HERE/'inputs.sha256')
    archive.prepare(folder,root)
    for f in ('apprendi.py','testk.py'):
        shutil.copyfile(ET/'et28'/f,root/'et28'/f)
    (root/'et35').mkdir()
    shutil.copyfile(ET/'et35/common.py',root/'et35/common.py')
def main():
    if not __debug__ or os.environ.get('PYTHONOPTIMIZE'):raise RuntimeError('Assertions required')
    if len(sys.argv)!=2:raise SystemExit('python replica.py /path/to/authorized/archives')
    with tempfile.TemporaryDirectory() as work:
        root=Path(work).resolve()
        prepare(Path(sys.argv[1]).resolve(strict=True),root)
        env=dict(os.environ,AD03_ROOT=str(root),PYTHONDONTWRITEBYTECODE='1',
                 OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1',OMP_NUM_THREADS='1')
        for script in ('data','predict','accounts','report','cash','check'):
            print('Executing',script,flush=True)
            subprocess.run([sys.executable,str(HERE/(script+'.py'))],check=True,cwd=HERE,env=env)
    if (HERE/'outputs.sha256').is_file():archive.verify(HERE/'outputs.sha256')
    print('AD03 checks passed',flush=True)
if __name__=='__main__':main()
