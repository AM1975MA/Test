"""Suddivide le tabelle complete in unità leggibili, senza arrotondare i valori."""
from pathlib import Path
import csv,sys
D,U=map(Path,sys.argv[1:3])
U.mkdir(exist_ok=True,parents=True)
for path in sorted(D.glob('*.csv')):
    with open(path) as f:
        rd=csv.DictReader(f); rows=list(rd)
    if path.stem in ('bande','bande_fattori'):
        by=['scenario','periodo'] if path.stem=='bande' else ['scenario','ramo','finestra']
    elif path.stem=='mesi':by=['area','periodo']
    elif path.stem in ('cataloghi','anni','meta','effetti','tutte'):by=['area']
    else:by=[]
    groups={}
    for row in rows:
        key=tuple(row[k] for k in by)
        groups.setdefault(key,[]).append(row)
    for k,data in groups.items():
        dest=U/('_'.join([path.stem,*k])+'.csv')
        with dest.open('w') as f:
            w=csv.DictWriter(f,fieldnames=rd.fieldnames,lineterminator='\n')
            w.writeheader();w.writerows(data)
        assert dest.stat().st_size<125000
    print(path.name,len(rows),len(groups))
