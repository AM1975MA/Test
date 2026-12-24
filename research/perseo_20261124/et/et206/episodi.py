"""Diagnosi successiva alla griglia. Ripete il conto senza una decisione di stop per volta."""
from simula import *
from inspect import getsource
code=getsource(account).split(' for tag in (')[0].replace('if r==0:', 'if False:')
code+="""
 t=np.load(V/f'segnali_{area}_C.npz');ix=t['ix']
 schedule=np.isin(np.arange(n),ix).astype('u1')
 brake=np.load(T/'C'/f'dist_{m}.npy')
 old=np.load(V/f'{area}_C_U-A_base.npz')
 f=old['ordini'];ids=t['U0'];w=t['U1'];mode=t['U2']
 # Sono sufficienti le posizioni effettivamente aperte, inclusi gli stop eseguiti.
 qty=np.zeros_like(brake);np.add.at(qty,(f['day'],f['id']),f['quantity']);qty=qty.cumsum(0)
 stop=f[f['stop']>0];qty[stop['day'],stop['id']]-=stop['quantity']
 change=(brake>.055)&(qty>1.e-6)&q['observed']&(np.minimum(q['O'],q['L'])<=q['PC']*.945)
 ref=old['nav'][-1]
 for k,l in zip(*np.where(change)):
  value=brake[k,l];brake[k,l]=.055
  new=sim('C','U-A',0,0,(ids,w,mode,zero,brake))
  rows[-1].update(data=day[k],titolo=q['tickers'][l],distanza=value,relativo=ref/new[-1]-1)
  brake[k,l]=value
 for k in range(82):
  sl=slice(mo[k],mo[k+1]);v=brake[sl].copy();brake[sl]=.055
  new=sim('C','U-A',0,0,(ids,w,mode,zero,brake))
  rows[-1].update(data=day[mo[k]],titolo='MESE',distanza=.055,relativo=ref/new[-1]-1)
  brake[sl]=v
"""
exec(code)
for a in ['USA','EU','TR','P']:
 account('TR' if a=='P' else a,'P' if a=='P' else 'Q');gc.collect()
x=pd.DataFrame(rows);x.to_csv(V/'singoli.csv',index=False)
x.drop(columns=['titolo']).assign(tipo=np.where(x.titolo=='MESE','mese','singola')).to_csv(R/'episodi.csv',index=False)
print(x.query("area=='P'").sort_values('relativo',ascending=False)[['data','titolo','distanza','cagr','dd','relativo']].head(10))
