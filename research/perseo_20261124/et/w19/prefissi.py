"""Prove avverse sui dati disponibili. Mai usate per decidere una variante."""
import conti as C, piani as P
from conti import *
def verify(m):
 b=P.H[m];z=model.market(m);ds=z.days
 cnt=0;worst=0
 # I 13 conti interni sono ripetuti fino a ogni taglio da ordini e serie interne.
 for g in groups:
  f=np.load(R/g/f'{m}_conti.npz')
  mo=b.M0
  with np.load(W/'ris'/g/(m+'_B.npz')) as out:
   a=np.array([f['interno_'+k] for k in keys]);f.close()
   for i,cut in enumerate(mo[47:81]):
    past=a.copy();past[:,cut-mo[27]+1:]=np.nan
    w,score=choice(past[:,:cut-mo[27]+1],mo[27:48+i]-mo[27])
    np.testing.assert_array_equal(w,out['ch'][:,i])
    worst=max(worst,abs(score-out['scores'][i]).max())
    cnt+=1
 assert worst<1.e-11
 # Il fit Ridge si ripete senza chiusure dal giorno di esecuzione e senza etichette non mature.
 nr=0;nh=0
 for j,dt in enumerate(['2024-01','2025-01','2026-06']):
  cut=ds.searchsorted(pd.Timestamp(dt+'-01'))+1
  h=cut+b.o;A=NS(**vars(b));A.hs=b.hs[b.hs<=h];A.feats=[]
  l=b.l.copy();l[h:]=np.nan
  for k in A.hs:
   ok,F=feature(l[k-127:k])
   y=l[k+21]-l[k] if k+26<=h else np.full(b.n,np.nan)
   A.feats.append((ok,F,y))
  for g,t in [('FULL','B'),('01A','S123'),('15B','E123')]:
   keep=U[f'{g}_{m}_{t}']
   new=ridge(A,keep)
   with np.load(W/'piani'/g/(m+'_'+t+'.npz')) as plans:
    assert new['I'][-1]==cut
    for name in ('pair','timing','I','betas'):
     np.testing.assert_allclose(new[name],plans[name][:len(new['I'])],atol=1.e-11,rtol=0)
    nr+=1
    # I prezzi, rendimenti e segnali di peso dopo l'istante ammesso sono oscurati.
    # Per gli eventi esterni il calendario e le identità sono gli ingressi W17 congelati.
    A.l=l;A.lr=b.lr.copy();A.lr[h:]=np.nan;A.mom=b.mom.copy();A.mom[h-1:]=np.nan
    A.events=[u for u in b.events if u.h<=h]
    P.H[m]=A;pair.cache_clear();fav.cache_clear()
    try:out=histplan(A,keep)
    finally:P.H[m]=b;pair.cache_clear();fav.cache_clear()
    for typ,(a,mode) in out.items():
     np.testing.assert_array_equal(a[0,b.ix<=cut,:5],plans[typ][0,b.ix<=cut,:5])
     np.testing.assert_array_equal(mode[0,:cut+1],plans[typ+'_mode'][0,:cut+1])
    nh+=1
 print(m,'scadenze interne',cnt,'scarto',worst,'ricalcoli Ridge e storici su prefisso',nr,nh,flush=True)
if __name__=='__main__':
 P.fc=sel.load_fc();P.H={m:hist(m) for m in M}
 for m in M:verify(m)
 # Per S11 l'intero trimestre di previsione è valutato togliendo i target dalla data limite.
 n=0
 for g in groups:
  for tag in ('B','E123','F123','S123','X123'):
   a=np.load(W/'ris'/g/('s11_'+tag+'.npy'))
   for k in range(pd.Period('2024-01','M').ordinal,pd.Period('2026-11','M').ordinal,3):
    snap=a[:,:12].copy();snap[snap[:,10]>=k,6:9]=np.nan
    snap[snap[:,9]>=k+3,:9]=np.nan
    ids=(snap[:,9]>=k)&(snap[:,9]<k+3)
    alt=model.from_pairs(snap)
    np.testing.assert_allclose(a[ids,12:],alt[ids,12:],atol=1e-12,rtol=0)
    n+=1
 print('Trimestri con esiti oscurati',n)

