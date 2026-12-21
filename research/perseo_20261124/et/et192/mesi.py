"""Diagnosi descrittiva successiva. Omette contributi mensili senza ricalcolare i piani successivi."""
from analisi import *
rows=[];out=[];action=[]
for m in areas:
 a=np.load(T/f'conti_{m}.npz');d=a['giorni'];ix=a['mesi'][-35:]
 dates=d[ix[:-1]];r=a['y'][:,:,0,41:75]
 for i,b in pairs+[(3,0),(5,0)]:
  for group,q in list(groups.items())[:2]:
   v=r[q,i]-r[q,b];full=v.sum(1)
   orig=np.median(np.expm1(full))
   resid=full[:,None]-v
   for j,date in enumerate(dates):
    rows.append([m,group,labels[i],labels[b],date[:7],orig,int((full>e).sum()),np.median(np.expm1(v[:,j])),np.median(np.expm1(resid[:,j])),int((resid[:,j]>e).sum()),int(((v.argmax(1)==j)&(v[:,j]>e)).sum())])
   good=positive(v)
   out.append([m,group,labels[i],labels[b],orig,np.median(np.expm1(good)),int((good>e).sum()),int((resid.min(1)>e).sum()),dates[np.argmax(np.median(v,axis=0))][:7]])
 actions=a['azioni']
 for j,date in enumerate(d):
  for i in [5,6]:
   x=actions[:,i,0,j]
   if x.any():action.append([m,labels[i],date,(x[:90]>0).sum(),int(x[90]>0)])
save(pd.DataFrame(rows,columns='area gruppo nome riferimento mese vantaggioCumulato vince meseRelativo senzaMese vinceSenza migliore'.split()),'mesi.csv')
save(pd.DataFrame(out,columns='area gruppo nome riferimento vantaggioCumulato senzaTre vinceSenzaTre vinceOgniOmissione meseMediano'.split()),'concentrazione.csv')
save(pd.DataFrame(action,columns='area nome data panieri catalogo'.split()),'date_azioni.csv')
