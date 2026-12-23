import pandas as pd,numpy as np
from pathlib import Path
R=Path('eq15')
d=pd.read_csv('tmp12/peer.csv');x=pd.read_csv(R/'catalogo.csv')
d['origine']=np.where(d.partenza==0,2020,2024)
key='ramo conto modello origine dal al'.split()
chk=x.query('ramo!="F"').merge(d,on=key)
print(d.partenza.unique(),len(chk),d.periodo.unique(),d.ramo.unique())
assert len(chk.drop_duplicates(key))>=336
for k in 'iniziale finale rendimento cagr dd ordini'.split():
 e=abs(chk[k+'_x']-chk[k+'_y']);print(k,e.max());assert e.max()<(1e-5 if k in ('iniziale','finale') else 1e-9)
x=pd.read_csv(R/'mesi91.csv');rows=[]
for (co,orig,tag),g in x.groupby(['conto','origine','ramo']):
 a=g.pivot(index='data',columns='modello',values='rendimento')
 for mod in ['X','UO']:
  rel=np.log1p(a[mod])-np.log1p(a.UNICA)
  for label,idx in [('intero',[]),('feb26',['2026-02-02']),('tre',rel.nlargest(3).index)]:
   w=rel.drop(idx);rows.append([co,orig,tag,mod,label,','.join(idx),np.expm1(w.sum()),np.prod(1+a[mod].drop(idx))-1,np.prod(1+a.UNICA.drop(idx))-1])
z=pd.DataFrame(rows,columns='conto origine ramo modello prova esclusi relativo cumulato unica'.split())
z.to_csv(R/'unica.csv',index=False,float_format='%.12g')
print(z.query('conto=="P" and origine==2024 and modello=="X" and ramo in ["H","K"]').to_string(index=False))
