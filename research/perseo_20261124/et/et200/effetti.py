"""Eventi di piano e attivazioni E, prima di protezioni ed esecuzione."""
from analisi import T,export,np,pd
rows=[];ev=[]
for m in ['TR','EU','USA']:
 a=np.load(T/f'coppie_{m}_0.npz')
 start=np.load(T/f'piani_{m}.npz')['mesi'][24]
 ix=a['ix']>=start
 f=pd.read_csv(T/f'conferme_{m}.csv')
 for name,key,col in [('UNICA/UO','D',0),('X','N',4)]:
  v=a[key][:,ix].reshape(3,91,-1,14)
  for cat,s in [('catalogo',slice(90,None)),('panieri',slice(None,90))]:
   q=f[(f.piano==col)&((f.j==90)==(cat=='catalogo'))]
   delayed=int(q.attesa.sum());unlock=int((q.ingresso==0).sum())
   ev.append([m,name,cat,q.ingresso.sum(),q.ingresso.sum()-delayed,delayed,unlock,delayed-unlock])
   for h in [1,2]:
    old,new=v[0,s],v[h,s]
    diff=(np.sort(old[:,:,:2],axis=2)!=np.sort(new[:,:,:2],axis=2)).any(2)
    if cat=='catalogo':assert not diff.any()
    rows.append([m,name,cat,'ABC'[h],diff.size,diff.sum(),diff.any(1).sum(),*(np.sum(old[:,:,k]!=new[:,:,k]) for k in (6,7,4))])
export('coppie',rows,'area modello gruppo variante piani coppieDiverse panieriConCambio cambiaF7 cambiaConfermaTop10 cambiaRiserva')
export('attese',ev,'area modello gruppo ingressiFasciaBassa immediati rinviati sbloccatiDopo maiSbloccatiNelPeriodo')
