"""Riesame esaustivo di ogni previsione esterna, mantenendo solo le chiusure anteriori."""
from annidato import *
import sys
for m in sys.argv[1:] or ['TR','USA','EU']:
 z=np.load('inputs/Perseo_F29/frozen/corrette/'+m+'.npz');d=pd.DatetimeIndex(z['dates']);x=np.log(z['close'])
 p,h,f,v=run(m,d,x)
 rows=[]
 for date in sorted(set(i[1] for i in p if i[1]>=pd.Timestamp('2022-04-01'))):
  k=d.get_loc(date)
  a,b,c,e=run(m,d,x[:k])
  for observed,expected in [(a,p),(b,h),(c,f)]:
   assert observed==[i for i in expected if i[1]<=date],(date,m)
  assert e==[i for i in v if i[3]<=date]
  rows.append([m,date,d[k-1],len(a),len(b),len(e),0])
 assert len(rows)==110
 pd.DataFrame(rows,columns='area esecuzione ultimo_prezzo segnali interni maturazioni scarti'.split()).to_csv(R/f'prefissi_{m}.csv',index=False)
 print(m,len(rows),flush=True)
