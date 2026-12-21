"""Risultati sui conti congelati e incertezza comune per mese. Rendimenti in frazioni."""
from origine import *
from campioni import calend,gruppi,indici,MESI
DATE=calend(); DUR=np.diff(DATE)[:,24:]
CONTR=[k+'/DIN' for k in POL[1:11]]+['W/M','W/PIANI','W/FERMO','E14_W/E14','E14_W/E14_M','UNICA_W/UNICA','UNICA_W/UNICA_M']
A,B=np.array([[CID(k) for k in s.split('/')] for s in CONTR]).T
def ref(x):
 return x.split('_')[0] if x.startswith(('UNICA','E14')) else 'DIN'
def boot(v,m):
 rate=365.2425/(DATE[m,58]-DATE[m,24])
 z=np.ascontiguousarray((v[:,:,0,41:75]*rate[:,None,None]).reshape(-1,34).T)
 frames=[]
 for h in (6,3,12):
  freq=campiona(h);med=[]
  for chunk in np.array_split(freq,60):
   g=np.expm1((chunk@z).reshape(len(chunk),len(m),len(POL)))
   med.append(np.stack([np.median(w,axis=1) for w in [g,g[:,m==2]]],1))
  r=np.concatenate(med);np.testing.assert_allclose(r[0,1],np.median(v[m==2,:,0,9],0),atol=1.e-10)
  frames.append(banda(r[:,:,A]-r[:,:,B],CONTR,h))
 save6(pd.concat(frames),'bande_conto.csv')
def anno(x,span):
 return np.expm1(x.sum(-1)*(365.2425/span.sum(-1))[:,None])
def temporal(g,v,m,roll,drop,years):
 x=v[:,:,0,41:75];span=DUR[m];ix=np.arange(34)
 for yr,subset in [('2024',ix[:12]),('2025',ix[12:24]),('2026_10',ix[24:])]:
  c=np.expm1(x[:,:,subset].sum(-1))
  for i,key in enumerate(POL):
   refi=CID(ref(key));t=c[:,i]-c[:,refi]
   years.append([*g,yr,key,ref(key),np.median(c[:,i]),np.median(c[:,i])-np.median(c[:,refi]),np.median(t),(t>1.e-12).sum()])
 for width in [12,24]:
  windows=[]
  for start in range(35-width):
   sl=slice(start,start+width);c=anno(x[:,:,sl],span[:,sl])
   windows.append(np.median(c,0)[A]-np.median(c,0)[B])
  for key,d in zip(CONTR,np.array(windows).T):
   roll.append([*g,key,width,len(d),(d>1.e-12).sum(),(d<-1.e-12).sum(),np.min(d),np.median(d),np.max(d)])
 for key,a,b in zip(CONTR,A,B):
  delta=(x[:,a]-x[:,b]).mean(0)
  order=np.argsort(-delta,kind='stable')
  for k in [1,3]:
   skip=order[delta[order]>1.e-12][:k]
   keep=~np.isin(ix,skip)
   c=anno(x[:,[a,b]][:,:,keep],span[:,keep])
   drop.append([*g,key,k,' '.join(MESI[24:][skip]),np.median(c[:,0])-np.median(c[:,1]),np.median(c[:,0]-c[:,1])])
def summary():
 y=np.load(T/'conti.npz')['y']; rs,ar=indici(R)
 allv=y.reshape(-1,len(POL),4,81);rows=[];comp=[];roll=[];drop=[];years=[];activities=[];weights=[]
 for phase,m,size,flag in gruppi(rs,ar,True):
  if m=='ESTERI' or (size in (40,60,80) and phase!='verifica'):continue
  v=allv[flag];n=len(v);g=[phase,m,size,n]
  if m=='TUTTI' and phase=='verifica' and size==0:boot(v,ar[flag])
  if phase in ('verifica','catalogo') and size not in (40,60,80):temporal(g,v,ar[flag],roll,drop,years)
  for i,key in enumerate(POL):
   j=CID(ref(key));good=((v[:,i,:,10]-v[:,CID('UNICA'),:,10])<=.010000000001).all(1)
   active=v[:,i,0,75:81];num=active[:,0]+active[:,1]
   activities.append([*g,key,*active.sum(0),np.median(num),np.median(active[:,2]),(num>0).sum(),np.median(v[:,i,0,11]-v[:,j,0,11])])
   for sc,code in enumerate(SC):
    x=v[:,i,sc];b=v[:,j,sc];diff=x[:,9]-b[:,9];dd=x[:,10]-b[:,10]
    rows.append([*g,key,ref(key),code,np.median(x[:,9]),np.median(x[:,9])-np.median(b[:,9]),np.median(diff),np.quantile(x[:,9],.1),np.median(x[:,10]),np.quantile(x[:,10],.90),np.quantile(x[:,10],.90)-np.quantile(b[:,10],.90),np.median(dd),(dd< -1.e-12).sum(),(diff>1.e-12).sum(),(diff< -1.e-12).sum(),good.sum(),*np.median(x[:,11:15],0),np.median(x[:,0]),np.quantile(x[:,1],.90)])
  if phase not in ('verifica','catalogo'):continue
  for key,a,b in zip(CONTR,A,B):
   for j,code in enumerate(SC):
    c=v[:,a,j];d=v[:,b,j];f=c[:,9]-d[:,9];dd=c[:,10]-d[:,10]
    comp.append([*g,key,code,np.median(c[:,9])-np.median(d[:,9]),np.median(f),(f>1.e-12).sum(),(f<-1.e-12).sum(),np.quantile(c[:,10],.9)-np.quantile(d[:,10],.9),np.median(dd),(dd<-1.e-12).sum(),(dd>1.e-12).sum(),np.median(c[:,11]-d[:,11]),np.median(c[:,13]-d[:,13])])
 for m in M:
  ev=pd.read_csv(O/f'calendario_{m}.csv');n=(ev.primario&ev.piano).sum()
  a=np.load(T/f'input_{m}.npz')['w'][:,:,-n:]
  for phase,ix in [('verifica',VAL),('scelta',TRN),('catalogo',[0])]:
   for i,key in enumerate(POL[:5]):
    c=a[ix,i];d=a[ix,0];differ=abs(c-d)>1.e-12
    weights.append([phase,m,key,c.size,(c>.5).sum(),(c<.5).sum(),((c==.75)|(c==.25)).sum(),differ.sum(),differ.any(0).sum(),differ.any(1).sum()])
 p='fase area taglia conti '
 for name,ls,cols in [
 ('economia.csv.gz',rows,'regola base scenario cagr diffMed medDiff p10 dd dd90 diff90 medDeltaDD miglioraDD vince perde entro4 ordini rotazione costi stop cagr58 dd90_58'),
 ('attivita.csv',activities,'regola rischio occasione fuoriPiano conOrdini segnali giorniOrdini medAzioni medFuoriPiano attivati medDeltaOrdini'),
 ('scarti.csv.gz',comp,'confronto scenario diffMed medDiff vince perde diff90 medDeltaDD miglioraDD peggioraDD medDeltaOrdini medDeltaCosti'),
 ('finestre.csv',roll,'confronto mesi finestre vince perde minimo mediana massimo'),
 ('omissioni.csv',drop,'confronto n omessi diffMed medDiff'),
 ('anni.csv',years,'anno regola base rendimento diffMed medDiff vince')]:
  save6(pd.DataFrame(ls,columns=(p+cols).split()),name)
 save6(pd.DataFrame(weights,columns='fase area regola casi primo secondo treQuarti discordi dateDiscordi contiDiscordi'.split()),'pesi.csv')
if __name__=='__main__':summary()
