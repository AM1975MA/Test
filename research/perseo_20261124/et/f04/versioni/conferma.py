"""F04. Ricalibrazione F7 dai contenitori ricostruiti, in cartella nuova.
Argomenti: USCITA_VERSIONI DIR_F29_COMPLETA ARCHIVI_MACRO DIR_D2 ZIP_W09 ZIP_W13 NUOVA.
DIR_F29_COMPLETA contiene Perseo_F29/frozen più i moduli M6 e F7.
"""
import csv,os,sys,hashlib,subprocess
from pathlib import Path
from zipfile import ZipFile
import numpy as np,pandas as pd
from shutil import copyfile
if not __debug__:raise RuntimeError('Usare Python senza ottimizzazione')
src,orig,arch,d2,w09,w13,out=[Path(x).resolve() for x in sys.argv[1:]]
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert sha(w09)=='aaeab3daf9d97c0b265c1786194941c37b073159c4912875456d85bbc79e96f3'
assert sha(w13)=='f7a4abc5e3af1cd2fd8f9b2ba7de5745df5d49a1c3d014679cf06acec7795fe6'
out.mkdir(parents=True,exist_ok=False)
os.chdir(out)
for key in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS','PYTHONDONTWRITEBYTECODE'):os.environ[key]='1'
os.environ.pop('PYTHONOPTIMIZE',None)
Path('orig').symlink_to(orig)
Path('archive').symlink_to(arch)
for d in ['W13','W09','rebuild/full','rebuild/prefix','D2/tmp','tabelle']:Path(d).mkdir(parents=True)
for nm in ['rebuild/full/pairs.pkl','rebuild/prefix/pairs.pkl','W09/ridge_full.csv.gz']:
    copyfile(src/nm,nm)
with ZipFile(w09) as a,ZipFile(w13) as b:
    for n,z in [('W09/f7.py',a),('W13/calibra.py',b)]:Path(n).write_bytes(z.read(n))
    # La diagnostica legge solo i sei campi esterni di ET12. Questi sono
    # i campi usati da ET182/prices.py senza trasformazioni. Non si simulano prezzi qui.
    for area in ['USA','EU','TR']:
        D=d2/'et12/dati/D2'
        with np.load(D/f'{area}.npz') as raw,np.load(D/f'{area}_aux.npz') as aux:
            data={k:raw[k] for k in ('ud1','uneg','recovery','cooldown_rule','risk_mode')}
            data['g7']=aux['g7']
        np.savez('D2/tmp/prices_'+area+'.npz',**data)
    for name in ['W09/f7.py','W13/calibra.py']:
        subprocess.run([sys.executable,'-B',name],check=True)
    records=[]
    def check(p,h):
        assert sha(Path(p))==h,p
        records.append([p,len(pd.read_csv(p)),h])
    for n,tag in [('W13/fonti.sha256','F7.csv'),('W13/esiti.sha256','calibrazione.csv')]:
        for line in b.read(n).decode().splitlines():
            h,k=line.split(None,1)
            if k.endswith(tag):check(k,h)
    for p,r in [('W09/f7.csv','W09/f7.csv'),('rebuild/cal.csv','verifiche/cal.csv')]:
        check(p,hashlib.sha256(a.read(r)).hexdigest())
    assert len(records)==6
    frame=pd.read_csv('rebuild/cal.csv')
    assert (frame.last_maturity.isna() | (pd.to_datetime(frame.last_maturity)<pd.to_datetime(frame.date).dt.to_period('M').dt.start_time)).all()
    assert (frame.known<frame.date).all()
    log=pd.read_csv('W13/calibrazione.csv')
    assert len(log)==162 and log.mese.nunique()==54 and (log.verifica=='OK').all()
    with Path('tabelle/conferma.csv').open('w',newline='') as f:
        writer=csv.writer(f,lineterminator='\n')
        writer.writerow(['file','righe','sha256_identico'])
        writer.writerows(records)
    print('OK',records)
