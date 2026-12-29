"""F03. Confronta gli output prodotti in cartelle di lavoro con i manifesti originali interni agli ZIP."""
import sys,hashlib,csv
from zipfile import ZipFile
from pathlib import Path
assert __debug__
A,ET,W,WX,W10,OUT=map(Path,sys.argv[1:])
def digest(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
rows=[]
def check(key,root,archive,manifest,keep=lambda k:True,kind='esiti'):
    with ZipFile(A/('Perseo_'+archive+'.zip')) as z:
        sha=z.read(manifest).decode().splitlines()
    for line in sha:
        h,n=line.split(None,1)
        n=n.lstrip('*')
        if not keep(n):continue
        if key=='W21N' and n.endswith('apertura_gennaio.csv'):mode='modello conservato'
        elif key=='W21N' and n.endswith('prefissi.txt'):mode='da W21 ricalcolato'
        else:mode=kind
        test=digest(root/n)
        rows.append([key,n,mode,h,test,int(h==test)])
        assert h==test,n
check('ET12–14',ET,'ET12_ET14_Ricerca','et12/SHA256SUMS',lambda n:n.startswith('results/'))
check('W10',W10,'W10','W10/esiti.sha256',lambda n:'_fit.' in n,'solo Ridge')
for i in [11,12,13,14,15,16]:
    k='W'+str(i)
    check(k,W,k,k+'/esiti.sha256',kind='esiti condizionati' if i==13 else 'esiti')
for k in ['W21','W21N','W22']:
    check(k,WX,k,k+'/esiti.sha256',kind='collaudo storico' if k=='W21N' else 'esiti')
    if k!='W21N':check(k,WX,k,k+'/privati.sha256',kind='esiti privati')
with OUT.open('w',newline='') as f:
    w=csv.writer(f)
    w.writerow(['test','file','ambito','atteso','ottenuto','identico'])
    w.writerows(rows)
from collections import Counter
print(len(rows),Counter(r[0] for r in rows))
