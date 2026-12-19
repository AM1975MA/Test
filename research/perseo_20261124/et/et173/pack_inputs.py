"""Compact private ET input subset. Run only on a complete Perseo archive from et/."""
import sys,shutil,hashlib
import numpy as np
from pathlib import Path
out=Path(sys.argv[1])
def cp(p):
    q=out/p;q.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,q)
for p in ['et166/data.py','et168/inputs.sha256','et172/train.py','et172/pred.sha256','private/ETF/Perseo_Q_Ricerca_20261213.zip']:
    cp(p)
for p in sorted(Path('et119/out').glob('forecast_*.csv.gz')):cp(p)
(out/'et165').mkdir(exist_ok=True)
for m in ['USA','EU','TR']:
    z=np.load(f'et172/{m}20.npy',mmap_mode='r')
    hold=[]
    for j in range(58):
        p=f'et165/{m}{j}.npz'
        a=np.load(p)
        np.savez_compressed(out/p,**{k:a[k] for k in ['tick','g','first','yi']})
        if j>=24:hold.append(z[(z[:,0]==j)&(z[:,1]==a['first'])])
    np.save(out/f'et172/{m}20.npy',np.vstack(hold))
    cp(f'et172/train_{m}.csv')
paths=[p for p in sorted(out.rglob('*')) if p.is_file() and p.relative_to(out).parts[0] in ('et165','et166','et168','et119','et172','private')]
(out/'compact.sha256').write_text(''.join(hashlib.sha256(p.read_bytes()).hexdigest()+'  '+p.relative_to(out).as_posix()+'\n' for p in paths))
