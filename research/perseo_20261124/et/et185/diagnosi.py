"""Diagnostica descrittiva a regole fisse. Non aggiunge candidati o test."""
from campioni import *
def main():
 a,r=leggi('conti');p,_=leggi('coppie')
 w=np.concatenate([np.load(TMP/f'segnali_{q}.npz')['w'] for q in ['train','valid']])
 rs,m=indici(r);y=a.reshape(-1,len(NOMI),4,75)
 out=[];extra=[];steps=[];fin=[]
 for fase,area,tag,loc in gruppi(rs,m):
  if fase not in ['verifica','catalogo','scelta'] or area=='ESTERI':continue
  b=y[loc];n=len(b);g=b[:,:,0,9];dd=b[:,:,0,10]
  for left,right in [('DIN','R3'),('DIRETTO','R3'),('DIRETTO','DIN'),('S11','R3'),('G1','G0'),('DIN','G1'),('DIN','UNICA'),('DIRETTO','UNICA')]:
   i=IDX(left);j=IDX(right);d=g[:,i]-g[:,j];dz=dd[:,i]-dd[:,j]
   out.append([fase,area,left,right,n,np.median(g[:,i])-np.median(g[:,j]),np.median(d),
    (d>1.e-12).sum(),(d< -1.e-12).sum(),(abs(d)<=1.e-12).sum(),(dz>.01+1.e-12).sum(),(dz<-.01-1.e-12).sum(),
    ((d>1.e-12)&(dz<=1.e-12)).sum(),np.min(d),np.max(d)])
  for h in [12,24]:
   roll=rolling(b[:,:,0],h);delta=np.median(roll,0)-np.median(roll[:,0],0)
   for k,v in enumerate(delta):fin.append([fase,area,NOMI[k],h,len(v),(v>1e-12).sum(),np.min(v),np.median(v),np.max(v)])
  if area!='TR':continue
  sel=loc.reshape(len(r),3)[:,2];plans=(p[0,:,11]==2)&(p[0,:,9]>=START)
  ww=w[sel][:,:,plans];x=p[sel][:,plans]
  din,dire=[ww[:,DINAM.index(k)] for k in ['DIN','DIRETTO']]
  assert np.all(din<=.5) and np.all(dire[din<.5]==din[din<.5]) and np.all(dire[dire!=din]>.5)
  for i in range(din.shape[1]):
   rows=x[:,i];act=din[:,i]<.5;extraAct=dire[:,i]>.5
   steps.append([fase,str(pd.Timestamp.fromordinal(int(rows[0,16])).date()),n,act.sum(),extraAct.sum(),
    len(np.unique(rows[act,14:16],axis=0)),len(np.unique(rows[extraAct,14:16],axis=0))])
  for k in ['DIN','DIRETTO','S11','R3','UNICA']:
   z=b[:,IDX(k),0,41:];ref=b[:,0,0,41:]
   for j,dt in enumerate(MESI[24:]):
    extra.append([fase,k,dt,n,np.median(np.expm1(z[:,j])),np.median(np.expm1(ref[:,j])),np.mean(z[:,j]-ref[:,j]),(z[:,j]>ref[:,j]+1e-12).sum()])
 for vals,file,cols in [(out,'appaiati','fase area modello ref n diffMed medDiff vince perde pari ddPeggio1 ddMeglio1 vinceSenzaPeggiorare minDiff maxDiff'),
                        (steps,'piani_TR','fase giorno n secondoDIN primoAggiuntoDIRETTO coppieSecondo coppiePrimo'),
                        (extra,'mesi_TR','fase modello mese n med medR3 vantaggioLog batteR3'),
                        (fin,'stabilita','fase area modello mesi finestre positive minDiff medDiff maxDiff')]:
  save(pd.DataFrame(vals,columns=cols.split()),file+'.csv')
if __name__=='__main__':main()
