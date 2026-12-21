"""Riscontri su rendimenti, episodi, filtri e bande. Opzionale il confronto con la revisione indipendente."""
from analisi import *
import sys
from pathlib import Path
a=pd.read_csv(O/'esiti.csv');b=pd.read_csv(O/'bande.csv')
assert len(a)==300 and len(b)==486 and ((b.lo<=0)&(b.hi>=0)).all()
assert pd.read_csv(O/'azioni.csv').diversiB.sum()==0
assert len(pd.read_csv(O/'stress.csv'))==1200
p=pd.read_csv(O/'audit.csv')
assert p.percorsi.sum()==1092 and p.eseguiti.sum()==470344 and p.omissioni.sum()==1756
assert p.erroreNAV.max()<1e-8 and p.erroreFee.max()<1e-9 and p.errorePrezzo.max()==0
for m in areas:
 z=np.load(T/f'X_{m}.npz')
 f=pd.read_csv(T/f'episodi_{m}.csv')
 assert len(f)==p.query('area==@m').omissioni.item()
 assert sum(f.tipo=='O_7')==np.count_nonzero(z['azioni'][:,0])
 assert z['sizes'].sum()==len(z['fills'])==p.query('area==@m').eseguiti.item()
 for h in [34,58]:
  y,_,v=load(m,h)
  for gr,q in groups.items():
   r=a[(a.area==m)&(a.mesi==h)&(a.gruppo==gr)].set_index('nome')
   np.testing.assert_allclose(r.loc[labels,['cagr','DD','Sh','So']],np.median(v[q,:,0],axis=0),atol=2e-12,rtol=0)
   assert r.loc['X','passa']<=r.loc['X','filtri']
   if h==34 and gr in ['catalogo','panieri']:
    mid=np.median(v[q,:,0],axis=0)[:,[0,2,3]]
    vec=np.r_[[mid[i]-mid[j] for i,j in pairs], [mid[9]-mid[7]-mid[6]+mid[4]]]
    for k in [3,6,12]:
     np.testing.assert_allclose(b.query('area==@m and gruppo==@gr and block==@k').d,vec.ravel(),atol=2e-12,rtol=0)
if len(sys.argv)>1:
 d=Path(sys.argv[1])
 for name,keys in [('esiti','area gruppo mesi nome'),('differenze','area gruppo mesi nome riferimento'),('bande','block area gruppo strategia riferimento metrica')]:
  u=pd.read_csv(O/(name+'.csv')).set_index(keys.split())
  t=pd.read_csv(d/(name+'.csv')).rename(columns={'q025':'p025','q975':'p975'})
  if name=='bande':t.loc[t.riferimento=='interazione',['strategia','riferimento']]=['X-C','B-A']
  t=t.set_index(keys.split())
  err=abs(u.loc[t.index,t.columns]-t)
  assert t.index.is_unique and np.isfinite(err).all().all() and err.max().max()<1e-10
  print(name,len(t),err.max().max())
print('ET193 OK')
