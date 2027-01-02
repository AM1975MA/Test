"""Riscontro senza pandas. Usa rapporti decimali e il solo set di fonti verificato da riesame.py."""
import sys,csv
from decimal import Decimal as D
from pathlib import Path
assert __debug__
out=Path(__file__).resolve().parent/'out'
def index(name,keys):
    with open(name) as f:
        rows=list(csv.DictReader(f))
    lookup={tuple(r[v] for v in keys.split()):r for r in rows}
    assert len(lookup)==len(rows)
    return lookup

src=Path(sys.argv[1])
co=index(src/'etf_rd_gruppi/g7/conti.csv','area gruppo scenario modello')
cp=index(src/'etf_rd_gruppi/g7/capienze.csv','area ritardo limite tipo modello')
g9=index(src/'etf_rd_gruppi/g9/conti.csv','area gruppo scenario modello')
saved=index(out/'confronti.csv','area sc mod')
def pct(x):return D(1)+D(x)/100
def check(a,b):
    assert abs(D(a)-D(b))<D('.0001')  # CSV a dieci cifre significative,(a,b)
def rest(r):
    return (pct(r['altri69'])/pct(r['ord22'])-1)*100
for m,k in [('B','G6B'),('I150','I150'),('F','G9-F'),('RQ','G8-RQ')]:
    hits=[]
    for a in ('TR','USA','EU'):
        for sc in ['c1','c2','v1','v2','s1','s2']:
            z=g9[a,'FULL',sc,'Z']
            if m in ('RQ','F'):r=g9[a,'FULL',sc,m]
            elif sc[0]=='v':r=cp[a,sc[1],'1','entrambi',m]
            else:r=co[a,'FULL',sc,m]
            for x,t in ((z,'Z'),(r,k)):
                b=saved[a,sc,t]
                check(b['restanti47'],rest(x))
                check(b['saldo'],10000*pct(x['forti'])*pct(x['altri69']))
            hits.append((D(r['finale'])>D(z['finale']),rest(r)>rest(z),D(r['forti'])>=D(z['forti'])))
    print(k,'saldo >, 47 >, 13 >= su 18',list(map(sum,zip(*hits))))
