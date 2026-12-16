"""One-command AD04 replay using audited AD03 dependencies."""
from pathlib import Path
import tempfile, os, sys, subprocess, importlib.util
HERE=Path(__file__).resolve().parent
OLD=HERE.parent/'ad03'
spec=importlib.util.spec_from_file_location('setup03',OLD/'replica.py')
old=importlib.util.module_from_spec(spec);spec.loader.exec_module(old)
def main():
    if not __debug__ or os.environ.get('PYTHONOPTIMIZE'):raise RuntimeError('Assertions required')
    if len(sys.argv)!=2:raise SystemExit('python replica.py /path/to/authorized/archives')
    old.archive.verify(HERE/'inputs.sha256')
    with tempfile.TemporaryDirectory() as work:
        root=Path(work).resolve()
        old.prepare(Path(sys.argv[1]).resolve(strict=True),root)
        env=dict(os.environ,AD03_ROOT=str(root),PYTHONDONTWRITEBYTECODE='1',
                 OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1',OMP_NUM_THREADS='1')
        for script in ('signals','forecast','relative','paths','evaluate','early','early_accounts','early_report','verify'):
            print('Executing',script,flush=True)
            subprocess.run([sys.executable,str(HERE/(script+'.py'))],check=True,cwd=HERE,env=env)
    if (HERE/'outputs.sha256').is_file():old.archive.verify(HERE/'outputs.sha256')
    print('AD04 checks passed',flush=True)
if __name__=='__main__':main()
