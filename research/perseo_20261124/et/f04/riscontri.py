"""F04. Verifica delle uscite da W10 a W15 e dei moduli di stima W32 e W35."""
from pathlib import Path
import numpy as np,pandas as pd,hashlib,sys,zipfile,io
T=Path(sys.argv[1]);D=Path(sys.argv[2]);ar=Path(sys.argv[3])
def sha(b):return hashlib.sha256(b).hexdigest()
ris=[]
def check(root,manifest,key=''):
    for row in manifest.read_text().splitlines():
        want,path=row.split('  ')
        if key and key not in path:continue
        f=root/path;buf=f.read_bytes();actual=sha(buf)
        assert actual==want,path
        ris.append([manifest.name,path,len(buf),want,actual])
for i in range(10,16):check(T/'r',T/f'r/W{i}/esiti.sha256')
assert len(ris)==219
check(T/'ridge',T/'r/W10/esiti.sha256','_fit.')
check(T/'prova32',T/'check32.sha256')
check(T/'prova35',T/'prova35/W35/stime_originali.sha256')
check(T/'prova35',T/'prova35/W35/esiti.sha256','/fit.csv')
assert len(ris)==219+6+94+94
pd.DataFrame(ris,columns='manifesto file byte attesa verificata'.split()).to_csv(D/'ripetuti.csv',index=False)
rec=[]
with zipfile.ZipFile(ar/'Perseo_W35.zip') as archive:
    for s in (T/'prova35/W35/stime_originali.sha256').read_text().splitlines():
        wanted,name=s.split('  ')
        compact=archive.read(name);replay=(T/'prova35'/name).read_bytes()
        with np.load(io.BytesIO(compact)) as a,np.load(io.BytesIO(replay)) as b:
            dropped=set(b.files)-set(a.files)
            assert dropped==({f'beta{j}' for j in range(13)} if 'FULL' not in name else set())
            for key in a.files:np.testing.assert_array_equal(a[key],b[key])
            rec.append([name,len(a.files),len(dropped),sum(b[x].size for x in dropped),sha(compact),sha(replay)])
pd.DataFrame(rec,columns='file matrici_confermate beta_ripristinati valori_ripristinati sha_compatto sha_originale_ricostruito'.split()).to_csv(D/'W35.csv',index=False)
print(len(ris),np.sum([r[1:4] for r in rec],axis=0))
