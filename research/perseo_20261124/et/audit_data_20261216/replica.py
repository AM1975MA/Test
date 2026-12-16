"""Reproduce the audit from the Git tree and six authorized ZIPs, in isolation."""
import argparse, hashlib, os, sys, tempfile, subprocess, zipfile
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor

HERE = Path(__file__).resolve().parent
ET55 = HERE.parent / 'et55'
def verify(p, digest):
    with p.open('rb') as f:
        if hashlib.file_digest(f,'sha256').hexdigest() != digest:
            raise ValueError(f'Checksum failed: {p.name}')
def manifest(p):
    rows = [s.split(None,1) for s in p.read_text().splitlines() if s.strip()]
    return {k:v for v,k in rows}
def check(p):
    pairs = manifest(p)
    for k,v in pairs.items():
        verify(p.parent/k,v)
    print(p.name, len(pairs), 'verified', flush=True)
def main():
    if not __debug__ or os.environ.get('PYTHONOPTIMIZE'):
        raise RuntimeError('Assertions must be enabled')
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('archives',type=Path,help='directory with private ET12, ET20, ET46, ET55, M4 and M5 ZIPs')
    args=parser.parse_args()
    folder=args.archives.resolve(strict=True)
    check(HERE/'inputs.sha256')
    check(ET55/'SHA256SUMS')
    private=manifest(ET55/'inputs.sha256')|manifest(ET55/'private.sha256')
    private={Path(k).name:v for k,v in private.items() if Path(k).name.startswith(
            ('Perseo_ET12_', 'Perseo_ET20_', 'Perseo_ET46-', 'Perseo_ET55-', 'Perseo_M4_', 'Perseo_M5_'))}
    assert len(private)==6
    for name,digest in private.items():
        verify(folder/name,digest)
    print('6 private archives verified',flush=True)
    with tempfile.TemporaryDirectory() as loc:
        signals=Path(loc)/'signals.csv'
        with zipfile.ZipFile(folder/'Perseo_ET46-54_Dati.zip') as archive:
            signals.write_bytes(archive.read('out/signals.csv'))
        env=dict(os.environ,AD01_SIGNALS=str(signals),PYTHONDONTWRITEBYTECODE='1',
                 OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1',OMP_NUM_THREADS='1')
        def run(script):
            command=[sys.executable,str(HERE/(script+'.py'))]
            if script in ('grid','coverage_d2','check_fills','check_freno'):
                command.append(str(folder))
            subprocess.run(command,check=True,cwd=HERE,env=env)
        with ThreadPoolExecutor(max_workers=2) as pool:
            list(pool.map(run, ['audit','rank','check_account','check_overlap','check_bands','check_dates','diagnostics',
                                'coverage_d2','check_fills','grid','check_freno']))
        run('figures')
    if (HERE/'outputs.sha256').exists():
        check(HERE/'outputs.sha256')
if __name__ == '__main__':
    main()
