"""Lettura descrittiva aggiunta dopo la verifica della concentrazione nel 2026."""
from pathlib import Path
import numpy as np,pandas as pd
R=Path('eq13')
m=np.load('esecuzione/A/segnali.npz')['m']
days=pd.DatetimeIndex(np.load('tmp12/prices_TR.npz')['dates'])[m]
data={v:np.load(R/(v+'_P.npz'))['nav'].reshape(91,5,4,83) for v in ['A','AM','CM','C']}
rows=[]
for label,k,u,v in [('nomi',4,'CM','AM'),('revisioni',1,'C','CM'),('totale',1,'C','A')]:
 for a,b in [(0,72),(72,82),(0,82)]+[(j,j+12) for j in range(0,72,12)]:
  def change(t):
   r=data[t][:,k,0,b]/data[t][:,k,0,a]
   return r**(365.2425/(days[b]-days[a]).days if b-a>12 else 1)-1
  x,y=change(u),change(v)
  rows.append([label,days[a],days[b],'CAGR' if b-a>12 else 'cumulato',x[-1],y[-1],x[-1]-y[-1],np.median((x-y)[:-1]),sum(x[:-1]>y[:-1])])
f=pd.DataFrame(rows,columns='confronto inizio fine misura dopo prima delta mediana vittorie'.split())
f.to_csv(R/'periodi.csv',index=False)
print(f.groupby('confronto').head(3).to_string(index=False))
