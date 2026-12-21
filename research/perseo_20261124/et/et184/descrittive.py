"""Sintesi descrittiva sulle ricette dell'estensione, senza aggiungere candidati o test."""
from comune import *
R=list(json.loads((O/'ricomposte.json').read_text()));ri=R.index
def main():
 a=np.load(W/'nuove.npy')
 bars=[];episodes=[];size=[];matched=[]
 for phase,rs in [('scelta',train),('verifica',valid),('tutti',np.arange(1,301)),('catalogo',np.array([0]))]:
  for area in M+(['TUTTI'] if phase!='catalogo' else []):
   z=a[:,rs]
   if area!='TUTTI':z=z[:,:,M.index(area)]
   z=z.reshape(len(R),-1,4,67)
   l=z[:,:,0,C:];x=z[:,:,0,0];d=z[:,:,0,1]
   if phase in ('verifica','tutti'):
    for tag in [40,60,80]:
     mask=(rs-1)//100*20+40==tag
     if area=='TUTTI':mask=np.repeat(mask,3)
     for j,k in enumerate(R):
      size.append([phase,area,k,tag,mask.sum(),np.median(x[j,mask]),np.quantile(d[j,mask],.90),np.sum(x[j,mask]>x[0,mask]+1e-10)])
   if phase not in ('verifica','catalogo'):continue
   for ini,end in [(0,12),(12,24),(24,36),(36,48),(48,58)]:
    result=np.expm1(l[:,:,ini:end].sum(-1))
    for j,k in enumerate(R):
     bars.append([phase,area,k,2022+ini//12,end-ini,np.median(result[j]),np.median(result[j]-result[0]),np.sum(result[j]>result[0]+1e-10)])
   win=[np.median(rolling(l,ww),axis=1) for ww in [12,24]]
   for ref,k in [('UNICA',k) for k in R if k!='UNICA']+[('R3','R2'),('R2senzaC','R2'),('S10','S11'),('S11','R3'),('E14','R3'),('E14','R2')]:
    j=ri(k);b=ri(ref)
    diff=l[j]-l[b];top=np.argsort(np.mean(diff,axis=0))[-3:];rm=np.delete(diff,top,axis=1).sum(axis=1)
    names='/'.join(str(np.datetime64('2022-01')+int(t)) for t in sorted(top))
    matched.append([phase,area,k,ref,diff.shape[0],np.median(x[j])-np.median(x[b]),np.median(x[j]-x[b]),np.sum(x[j]>x[b]+1e-10),np.sum(abs(x[j]-x[b])<=1e-10),np.quantile(d[j],.9)-np.quantile(d[b],.9),np.sum(d[j]<d[b]-1e-10),np.sum((x[j]>x[b]+1e-10)&(d[j]<d[b]-1e-10)),np.sum((d[j]<=d[b]+.01000000001)&(x[j]>x[b]+1e-10)),np.sum(win[0][j]>win[0][b]+1e-10),np.sum(win[1][j]>win[1][b]+1e-10),names,np.median(rm)*12/55,np.sum(rm>1e-10)])
   if phase=='verifica':
    for j,k in enumerate(R):
     for t,v in enumerate(win[0][j]):episodes.append([area,k,t+1,v,win[0][0,t]])
 save(pd.DataFrame(size,columns='fase area modello taglia n med dd90 vince'.split()),'taglie_extra.csv')
 save(pd.DataFrame(bars,columns='fase area modello anno mesi medRend medDiff vince'.split()),'anni_extra.csv')
 save(pd.DataFrame(episodes,columns='area modello inizio med unica'.split()),'finestre_extra.csv.gz')
 save(pd.DataFrame(matched,columns='fase area modello ref n diffMed medDiff vince pari deltaDD ddMigliore vinceEntrambi vinceEntro1Base vince12 vince24 mesiTolti logSenza3 vinceSenza3'.split()),'appaiati_extra.csv')
if __name__=='__main__':main()
