import os
for name in ['OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS','POLARS_MAX_THREADS']:
    os.environ[name]='1'
import sys,json,subprocess
from concurrent.futures import ProcessPoolExecutor
import pandas as pd
from src.data import ROOT,C
from src.noise import auditpath,family
from src.gates import fingerprints,require

def check():
    if not __debug__: raise RuntimeError('assertions required')
    d=ROOT/'results'
    d.mkdir(exist_ok=True)
    gate=d/'gate00.json'
    gate.unlink(missing_ok=True)
    test=subprocess.run([sys.executable,'-m','pytest','-q','tests'],cwd=ROOT,
                        capture_output=True,text=True)
    (d/'00_tests.txt').write_text(test.stdout+test.stderr)
    print(test.stdout,test.stderr,flush=True)
    test.check_returncode()
    with ProcessPoolExecutor(max_workers=4) as pool:
        rows=[r for batch in pool.map(auditpath,range(C['simulations'])) for r in batch]
    df=pd.DataFrame(rows)
    df.to_csv(d/'00_seeds.csv',index=False)
    tests=pd.DataFrame(family(df))
    tests.to_csv(d/'00_tests.csv',index=False)
    passed=bool((tests.p_holm>C['family_error']).all())
    print(tests.to_string(index=False),flush=True)
    gate.write_text(json.dumps({'pass':passed,'hashes':fingerprints()},indent=2)+'\n')
    require()

if __name__=='__main__':
    if sys.argv[1:]==['00']:
        check()
    elif sys.argv[1:]==['verify']:
        require()
    else:
        raise SystemExit('python run.py 00 | verify')
