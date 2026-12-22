"""Diagnosi successiva al risultato, nessuna nuova politica di trading."""
from analisi import *
def main():
 rows=[];grouped=[];patch=[]
 for m in ['TR','EU','USA']:
  z=np.load(T/f'riduzione_{m}.npz');rk=z['rankings'];g=z['leaders'];dates=pd.DatetimeIndex(z['dates']);ms=z['mask'][90::91]
  u=np.load('tmp/prices_'+m+'.npz');d=pd.DatetimeIndex(u['dates']);op=u['O'];seen=u['observed']
  for t,date in enumerate(dates):
   day=d.get_loc(date);ra=np.flatnonzero(rk[t]>=0);ra=ra[np.argsort(rk[t,ra])]
   assert np.array_equal(rk[t,ra],np.arange(len(ra)))
   groups={}
   for code in ra:groups.setdefault(int(g[t,code]),[]).append(int(code))
   # Ricostruzione dell'ordine senza perdere la posizione interna dei membri.
   pairs=[(int(rk[t,c]),c) for k,v in groups.items() for c in v]
   np.testing.assert_array_equal([x[1] for x in sorted(pairs)],ra)
   if m=='TR':
    grouped.append([[int(k),[[int(rk[t,i])+1,int(i)] for i in v]] for k,v in groups.items()])
   a=ra[:10]
   r=np.full(len(op[0]),np.nan)
   ok=seen[day].astype(bool)&seen[day+20].astype(bool)
   r[ok]=op[day+20,ok]/op[day,ok]-1
   for j in (1,2):
    b=ra[ms[j,t,ra]][:10];old=a[~np.isin(a,b)];new=b[~np.isin(b,a)]
    assert len(old)==len(new)
    complete=bool(np.isfinite(r[np.r_[a,b]]).all())
    rows.append([m,date.date(),variants[j],len(old),int(complete),np.nanmean(r[a])-np.nanmean(r[b]),np.nansum(r[old]),np.nansum(r[new]),np.isfinite(r[old]).sum(),np.isfinite(r[new]).sum()])
  for j in (1,2):
   a=np.array([i[3:] for i in rows if i[0]==m and i[2]==variants[j]],float)
   full=a[(a[:,1]==1)&(a[:,0]>0)]
   if len(full):
    n=full[:,0].sum()
    patch.append([m,variants[j],len(full),int(n),full[:,3].sum()/n,full[:,4].sum()/n,np.mean(full[:,2]),sum(full[:,2]>0)])
 export('ricambio_mesi',rows,'area mese variante cambi dieciCompleti differenza sommaRimossi sommaNuovi validiRimossi validiNuovi')
 export('ricambio',patch,'area variante mesiCompletiConCambio sostituzioni mediaRimossi mediaNuovi divarioDieci mesiFavorevoliA')
 import json
 (T/'gruppi.json').write_text(json.dumps(grouped,separators=(',',':')))
if __name__=='__main__':main()
