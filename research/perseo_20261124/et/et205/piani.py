"""Applica le due combinazioni incrociate senza rieseguire la selezione."""
import numpy as np, shutil
from pathlib import Path
T=Path('tmp205');T.mkdir(exist_ok=True)
Path('et205/out').mkdir(exist_ok=True,parents=True)
shutil.copyfile('tmp204/olc.npz',T/'olc.npz')
for m in ('TR','EU','USA'):
 p=np.load(f'tmp204/piani_{m}.npz')
 idx=np.r_[:273,182:273,91:182]
 sen=np.r_[:273,91:182,182:273]
 x={k:p[k][idx] if k in ('w','ids','mode','alert','r') else p[k] for k in p.files}
 assert np.array_equal(x['ids'][:,4],p['ids'][sen,4])
 x['sensore']=np.ascontiguousarray(p['w'][sen,4])
 assert np.array_equal(x['sensore']>0,x['w'][:,4]>0)
 np.savez_compressed(T/f'piani_{m}.npz',**x)
 a=np.load(f'tmp204/lista_{m}.npz')
 assert a['mask'].all()
 np.savez_compressed(T/f'lista_{m}.npz',**{k:a[k] if k!='mask' else a[k][[0,1,2,2,1]] for k in a.files})
 print('Piani',m,flush=True)
for path,target in [('tmp204/motore.cpp','motore.cpp'),('et202/lettura.cpp','lettura.cpp')]:
 src=Path(path).read_text()
 marker=') {\n    const Market& m=*market;'
 assert src.count(marker)==1
 src=src.replace(marker,', const double* detector, uint8_t* flags'+marker)
 before='double pg=tar.x[0]*gap[tar.id[0]]+tar.x[1]*gap[tar.id[1]];'
 assert src.count(before)==1
 src=src.replace(before,'''// Il rilevatore usa il vettore lordo distinto. Per i controlli
            // il calcolo originario resta identico, incluso l'ordine degli addendi.
            double pg=tar.x[0]*gap[tar.id[0]]+tar.x[1]*gap[tar.id[1]];
            if (detector) {
                pg=0.;
                for(int i=0;i<2;++i){
                    int j=ids[2*h+i];
                    double w=detector[2*h+i];
                    if(j<cash && w>0.) pg+=w*gap[j];
                }
            }''').replace('int rule=h<0','flags[k]=systemic;\n        int rule=h<0')
 assert 'flags[k]=' in src
 (T/target).write_text(src)
