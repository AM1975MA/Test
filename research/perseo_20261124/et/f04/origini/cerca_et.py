"""Ricerca sigle nei documenti di testo e nei sorgenti degli archivi iniziali ET."""
import re,csv,sys,zipfile
from riesegui import ingressi
d=ingressi(sys.argv[1])
with open('indagine_et.csv','w') as f:
    w=csv.writer(f);w.writerow(['sigla','archivio','documenti_esaminati','richiami'])
    for n in range(5,10):
        a=d[f'Perseo_ET0{n}_Ricerca.zip']
        z=zipfile.ZipFile(a)
        q=[p for p in z.namelist() if p.endswith(('.md','.txt','.py','.html','.json')) and not re.search('AZ[0-9]',p,re.I)]
        for k in range(1,5):
            rx=re.compile(r'(?<![A-Za-z0-9])ET[ _\-#]*0?'+str(k)+r'(?!\d)',re.I)
            occ=0
            for p in q:
                s=z.read(p).decode('utf-8-sig','replace')
                occ+=len(rx.findall(p))+len(rx.findall(s))
            w.writerow([f'ET0{k}',a.name,len(q),occ])
