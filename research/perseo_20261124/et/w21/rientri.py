"""Verifica indipendente delle date di rientro di T, con le barre originali e lo stop effettivo."""
from pathlib import Path
import numpy as np,pandas as pd,sys
sys.path.insert(0,str(Path('W10').resolve()))
import conto
p=Path('W21/privato')
total=np.zeros(6,int)
for area in ['TR','USA','EU']:
 op,lo,pc,obs,conf,med,div=conto.griglia(area,area=='TR')
 ts=np.zeros(6,int)
 for fn in sorted(p.glob('*_'+area+'.npz')):
  with np.load(fn) as z:
   d=pd.DatetimeIndex(z['dates']).to_period('M')
   start=int(z['start'])
   shift=np.take([0,-1,1],z['T_gate'])
   for tag,lag,bps in [('',0,10),('_ritardo',1,10),('_severo',1,50)]:
    gate={}
    for fill in z['T'+tag+'_ord']:
     i=int(fill['day']);j=int(fill['id'])
     if fill['stop']:
      assert j not in gate
      price=float(fill['price'])/(1-bps/10000)
      prev=pc[i,j];deep=price<=.92*prev
      assert abs(price-.92*prev)>1.e-10
      delay=shift[i-lag-start]
      gate[j]=(i,i+(4 if deep else 2)+delay,i+(7 if deep else 4)+delay,(price+prev)/2)
      ts[0]+=1
     elif fill['qty']>0 and j in gate:
      k,a,b,level=gate.pop(j);ts[1]+=1;ts[2]+=int(d[i]!=d[k])
      assert i>=a
      if i<b:
       assert np.any(conf[a-lag-3:i-lag-2,j]>=level)
       ts[3]+=1
      ts[4]+=int(d[k]!=d[min(b,len(d)-1)])
      ts[5]+=int(d[k]!=d[i] and shift[k-lag-start]!=shift[i-lag-start])
 print(area,*ts)
 total+=ts
print('Totali',*total)
print('Stop, primo riacquisto, riacquisto in un mese successivo, conferma anticipata, scadenza oltre il mese in caso di riacquisto, diverso parametro al rientro in un altro mese.')
