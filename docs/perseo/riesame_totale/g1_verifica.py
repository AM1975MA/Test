"""Sintesi descrittiva successiva a G1. Solo libreria standard."""
import csv
from pathlib import Path
from collections import Counter

def rows(name):
    with Path(__file__).with_name(name+'.csv').open(encoding='utf-8-sig',newline='') as f:
        return [r for r in csv.DictReader(f) if r['periodo']=='intero']

a=rows('G1_variabili')
b=rows('G1')
assert len(a)==len({(r['area'],r['orizzonte'],r['blocco']) for r in a})==90
assert all(int(r['meta'])==30 for r in a)
pos=[r for r in a if all(float(r[k])>0 for k in ('aggiunto','omesso','mse_aggiunto','mse_omesso'))]
assert Counter(r['orizzonte'] for r in pos)=={'5c1':3,'5c2':3,'21c1':2}
assert max(map(lambda r:int(r['concorde']),a))==11
assert len(b)==60
hold=[r for r in b if r['riferimento']=='H']
assert len(hold)==12 and all(float(r['inf'])<=0 for r in hold)
assert [(r['area'],r['scenario']) for r in hold if float(r['sup'])<0]==[('TR','s2')]
assert sum(float(r['inf'])>0 and r['area']=='USA' and r['riferimento']=='V' for r in b)==3
for r in pos:
    print(r['area'],r['orizzonte'],r['famiglia'],r['concorde'])
