"""Diagnostica aggiuntiva a monte del conto. Nessuna selezione sui risultati."""
import conti as co
from conti import *
# A parità di calendario e coppia, varia solo la mappa dei pesi.
raw=co.trail
def common(*args):
 a=list(args);assert a[15] in [1,2]
 a[15]=1
 return raw(*a)
co.trail=common
for code in models:
 g=history(code)
 y=report('D_'+code,g,one,'D')
 if code=='U':assert np.array_equal(y,Z['UNICA_nav'])
 g=local(I,R['pair'][:,0],code,mo[27])
 y=report('W_'+code,g,one)
 if code=='U':assert np.array_equal(y,np.load(P/(m+'_nav.npz'))['R_U_0_0'])
co.trail=raw
pd.DataFrame(rows,columns='area regola stress mesi CAGR DD inizio fine ordini stop costi'.split()).to_csv(P/(m+'_pesi.csv'),index=False)
np.savez_compressed(P/(m+'_pesi_ordini.npz'),**orders)
np.savez_compressed(P/(m+'_pesi_nav.npz'),**series)
# Tutte le date esterne. Oscura i rendimenti dalla seduta di decisione compresa e le chiusure future.
# Controlla obiettivi e volatilità prima dell'esecuzione, non il prezzo a cui si esegue.
a=[]
for li in range(3):
 pp=R['pair'][:,li]
 for code in models:
  g=local(I,pp,code,mo[27])
  for h in I[-55:]:
   j=offset+h
   src=[(lr,j),(l,j),(mom,j-1),(q['C'],h)]
   held=[v[p:p+7].copy() for v,p in src]
   for v,p in src:v[p:p+7]=np.nan
   try:
    z=local(I,pp,code,mo[27])
    for u in [1,2,3]:
     assert np.array_equal(z[u][:h+1],g[u][:h+1])
    assert np.array_equal(z[4][:,:h+1],g[4][:,:h+1])
    a.append([m,dates[h],li,code,0])
   finally:
    for (v,p),old in zip(src,held):v[p:p+7]=old
pd.DataFrame(a,columns='area mese penalita_indice mappa scarti'.split()).to_csv(P/(m+'_tagli.csv'),index=False)
print(m,len(a),'tagli OK')
