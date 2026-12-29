"""Confronto di tutte le serie con gli originali e lettura dei prospetti F03."""
from pathlib import Path
import numpy as np,pandas as pd,sys
assert __debug__
P,A,B,F,OUT=map(Path,sys.argv[1:])
rows=[]
areas=['TR','USA','EU']
for n,E in enumerate((A,B),1):
    meta=pd.read_csv(E/'meta.csv').query("periodo=='intero' and contro=='BP'").set_index(['area','scenario','cassa'])
    for area in areas:
        if n==1:
            for tag in ('ordini','nav'):
                name=f'{area}_{tag}.npz'
                with np.load(P/name) as old,np.load(E/name) as new:
                    assert set(old.files)==set(new.files)
                    assert len(new.files)==624+(tag=='nav')
                    for key in old.files:np.testing.assert_array_equal(old[key],new[key])
        c=pd.read_csv(E/f'{area}_percorsi.csv').query("periodo=='intero'")
        for (sc,mode),g in c.groupby(['scenario','cassa']):
            table=g.pivot(index='gruppo',columns='ramo',values='CAGR')
            delta=(table.H-table.BP).drop('FULL')
            assert len(delta)==30
            q=meta.loc[area,sc,mode]
            assert abs(q.mediana_CAGR-delta.median())<1.e-7 and q.vince_CAGR==(delta>1e-9).sum()
            f=table.loc['FULL']
            rows.append(dict(area=area,ritardo=n,scenario=sc,modo=mode,H=f.H,BP=f.BP,ETF=f.ETF,H_BP=f.H-f.BP,
                H_ETF=f.H-f.ETF,mediana_H_BP=delta.median(),vittorie_H_BP=int(q.vince_CAGR)))
df=pd.DataFrame(rows)
df.to_csv(OUT/'sensibilita.csv',index=False,float_format='%.12g')
print(df[df.modo=='prenotata'].to_string(index=False))
def read(s):
    return float(s.strip().replace('−','-').replace('%','').replace('.','').replace(',','.'))
def parse_section(title):
    section=F.read_text().split('| '+title+' |')[1].split('\n\n')[0].splitlines()[2:]
    return [[x.strip() for x in line.split('|')[1:-1]] for line in section if line.startswith('|')]
C=pd.read_csv(A/'cataloghi.csv').query("periodo=='intero' and cassa=='prenotata'").set_index(['area','scenario','ramo'])
checks=[]
def verify(area,sc,model,field,places,num):
    x=C.loc[(area,sc,model),field]
    checks.append(dict(area=area,scenario=sc,ramo=model,voce=field,originario=read(num),ricalcolato=x,
                       arrotondato=round(float(x),places),coerente=read(num)==round(float(x),places)))
for area,*v in parse_section('CAGR con doppio limite'):
    sc='vol1' if area.endswith('stress') else 'cap_rit'
    for m,num in zip(['BP','H','R','ETF','M126'],v,strict=True):
        verify(area.split()[0],sc,m,'CAGR',2,num)
for m,old,*v in parse_section('Catalogo TR'):
    for (field,places),num in zip([('CAGR',2),('MaxDD',2),('Calmar',3),('Sortino',3),('finale',0)],v,strict=True):
        verify('TR','cap_rit',m.replace(' con modalità BP','_modoBP'),field,places,num)
checks=pd.DataFrame(checks)
assert len(checks)==50
print(checks[~checks.coerente])
checks.to_csv(OUT/'cifre_F03.csv',index=False,float_format='%.12g')
