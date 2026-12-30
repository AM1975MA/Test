"""Diagnosi dopo gli esiti. Si ritarda di una seduta il piano libero c1."""
import simula as f
from simula import np,pd,Q,V,mo,days,eta
f.sc='c2'
f.prep(f.sc)
f.checks.clear()
with np.load(V/'c1.npz') as z:ids=z['ids']
f.private['ids']=ids
with np.load('sim3/TR_nav.npz') as r:hv=r['lungo_FULL_c1_H'][mo]
forti=hv[1:]/hv[:-1]>=1.1
t=np.arange(82);ordinari=(t>=24)&(t<47)&~forti
rows=[]
for name in 'gEX':
    v,o=f.conto(ids,name)
    r=np.diff(np.log(v[mo]))
    rows.append(dict(conto=name,piano='libero_c1',esecuzione='c2',finale=v[-1],
         CAGR=100*((v[-1]/v[0])**(365.2425/((days[-1]-days[0])/np.timedelta64(1,'D')))-1),
         MaxDD=100*(v/np.maximum.accumulate(v)-1).min(),ord22=100*np.expm1(r[ordinari].sum()),
         r36=100*np.expm1(r[24:60].sum()),stallo36=(eta(v)[mo[24]+1:mo[60]+1]>=63).sum(),
         numero=(r[forti]>=np.log(1.1)-1.e-12).sum(),ordini=len(o),spese=o['fee'].sum(),
         errore_max=f.checks[-1]['errore_max']))
np.savez_compressed(V/'ritardo.npz',**f.private)
pd.DataFrame(rows).to_csv(Q/'ritardo.csv',index=False,float_format='%.12g')
