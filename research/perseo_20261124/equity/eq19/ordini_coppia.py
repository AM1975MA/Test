"""Diagnosi dell'ordine dei primi due USA a parità di insieme selezionato. Nessun nuovo backtest."""
import pandas as pd,numpy as np
z=pd.read_csv('tmp19/traccia.csv.gz').query("area=='TR' and paniere==0")
a=z[z.metodo=='R149'].set_index('mese');b=z[z.metodo=='H149'].set_index('mese')
s=pd.read_csv('eq19/attribuzione.csv').set_index('mese')
rows=[]
for month in a.index:
 x,y=a.loc[month],b.loc[month]
 src=lambda g:(g.usa1,g.usa2)
 tr=lambda g:(g.titolo1,g.titolo2)
 group='identica' if src(x)==src(y) else 'invertita' if src(x)==src(y)[::-1] else 'un titolo' if len(set(src(x))&set(src(y)))==1 else 'diversa'
 rows.append([month,group,' '.join(src(x)),' '.join(src(y)),len(set(tr(x))&set(tr(y))),int(x.diretto1)+int(x.diretto2),int(y.diretto1)+int(y.diretto2),s.loc[month,'R149']-s.loc[month,'H149']])
p=pd.DataFrame(rows,columns='mese fonte due_nuovi due_storici sovrapposizione_TR diretti_R diretti_H scarto_log'.split())
assert p.query("fonte=='identica'").sovrapposizione_TR.eq(2).all()
print(p.groupby(['fonte','sovrapposizione_TR']).scarto_log.agg(['size','sum']))
p.to_csv('eq19/ordine.csv',index=False)
