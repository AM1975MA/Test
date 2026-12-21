"""Analisi di sensibilità ET184 con nuovi confronti dichiarati a risultati aperti."""
from blocchi import *
R=list(json.loads((O/'ricomposte.json').read_text()));ri=R.index
def simultaneous(d,labels,h):
 err=d[1:]-d[0]
 sd=err.std(0,ddof=1);nz=sd>1e-11
 mx=(np.abs(err)/np.where(nz,sd,np.inf)).max(1)
 c=np.quantile(mx,.95,method='higher')
 lo,hi=np.quantile(d[1:],[.025,.975],axis=0)
 lines=[]
 for i,(area,tag) in enumerate(labels):
  v=d[0,i];e=sd[i]
  lines.append([area,h,tag,v,lo[i],hi[i],v-c*e if nz[i] else np.nan,v+c*e if nz[i] else np.nan,(1+np.sum(mx>=abs(v)/e))/(1+B) if nz[i] else np.nan])
 return pd.DataFrame(lines,columns='area blocco contrasto delta lo hi simultLo simultHi pMax'.split())
def factorial():
 effects=pd.read_csv(O/'effetti.csv').query("area=='TR'")
 pairs={k:([idc(v) for v in x.con],[idc(v) for v in x.senza]) for k,x in effects.groupby('fattore')}
 checks=[]
 for h in [6,3,12]:
  vals=[];labels=[]
  z=np.load(W/f'boot{h}.npy')
  for tag,(a,b) in pairs.items():
   diff=np.median(z[:,:,a]-z[:,:,b],axis=-1)
   for j,ar in enumerate(areas):
    vals.append(diff[:,j]);labels.append((ar,tag))
   vals.append(diff[:,1]-.5*(diff[:,2]+diff[:,3]));labels.append(('TR meno media USA EU',tag))
  checks.append(simultaneous(np.stack(vals,axis=1),labels,h))
 q=pd.concat(checks);save(q,'test_fattori.csv')
 x,r,m=openall()
 subsets={'scelta':np.isin(r,train),'verifica':np.isin(r,valid),'tutti':r>0,'catalogo':r==0}
 lines=[]
 for ns,ii in subsets.items():
  for area in areas:
   if ns=='catalogo' and area=='TUTTI':continue
   for size in ([0,40,60,80] if ns!='catalogo' else [100]):
    i=ii & universe(m,area)
    if size in [40,60,80]:i&=(r-1)//100*20+40==size
    y=x[:,i,0,C:]
    for start,stop in [(0,58),(0,12),(12,24),(24,36),(36,48),(48,58),(24,58)]:
     med=np.median(np.expm1(y[:,:,start:stop].sum(-1)/years(m[i],start,stop)),axis=1)
     for tag,(a,b) in pairs.items():
      delta=med[a]-med[b]
      lines.append([ns,area,size,i.sum(),2022+start//12,stop-start,tag,len(delta),np.median(delta),np.sum(delta>1e-10),np.sum(abs(delta)<=1e-10),np.min(delta),np.max(delta)])
 df=pd.DataFrame(lines,columns='fase area taglia n anno mesi fattore coppie med positivi pari minimo massimo'.split());save(df,'fattori_periodi.csv.gz')
 h=df.query("fase=='verifica' and taglia==0 and mesi==58")
 assert np.max(abs(h.set_index(['area','fattore']).med-pd.read_csv(O/'robustezza.csv').set_index(['area','fattore']).med))<1e-10
 save(df.query("fattore=='C' and (taglia in [0,100] or mesi==58)"),'concordanza.csv')
def cdiagnosis(z,idx,m):
 out=[];dias=[]
 for area in M:
  a=z[:,idx&(m==area),0,C:]
  calendar=np.load(W/f'indice_{area}.npz')['date']
  rec=np.concatenate([np.load(x)['events'] for x in sorted(W.glob(f'ord_{area}_*.npz'))])
  rec=rec[np.isin(rec[:,0],valid)]
  dates=calendar[rec[:,1]].astype('datetime64[M]')
  for k0 in ['S10','UNICA']:
   raw=a[ri('S11')]-a[ri(k0)]
   if k0=='S10':assert abs(raw[:,:24]).max()<1e-12
   for start in [0,24]:
    log=raw[:,start:]
    top=np.argsort(np.mean(log,axis=0))[-3:]
    remain=np.delete(log,top,axis=1)
    yr=12/remain.shape[1];om=np.median(remain.sum(1))*yr
    names=[str(np.datetime64('2022-01')+int(t+start)) for t in sorted(top)]
    out.append([area,k0,58-start,np.median(np.expm1(a[ri('S11'),:,start:].sum(1)/years(m[idx&(m==area)],start,58)))-np.median(np.expm1(a[ri(k0),:,start:].sum(1)/years(m[idx&(m==area)],start,58))),np.sum(log.sum(1)>1e-10),np.sum(log.mean(0)>1e-10),np.sum(abs(log.mean(0))<=1e-10),'/'.join(names),om,np.sum(remain.sum(1)>1e-10)])
   for t in range(58):
    dt=np.datetime64('2022-01')+t;ix=dates==dt;flip=rec[ix&(rec[:,4]==1)]
    dias.append([area,k0,str(dt),ix.sum(),len(flip),len(set(flip[:,0])),len(set(tuple(e) for e in flip[:,1:4])),raw[:,t].mean(),np.median(raw[:,t]),(raw[:,t]>1e-10).sum()])
 save(pd.DataFrame(out,columns='area ref mesi diffMed vince mesiPlus mesiPari esclusi logSenza3 vinceSenza3'.split()),'episodi.csv')
 save(pd.DataFrame(dias,columns='area ref mese proposte inversioni panieri coppieData vantaggioMedioLog medianaLog vince'.split()),'mesi_C.csv')
def extension():
 ar=np.load(W/'nuove.npy');raw=np.load(W/'senza.npy')
 assert np.max(abs(ar[:,:,0,0,0]-raw[:,:,0,0,0]))<1e-12
 z=ar.reshape(len(R),-1,4,67);q=raw.reshape(len(R),-1,67)
 r=np.repeat(np.arange(301),3);m=np.tile(M,301)
 idx=np.isin(r,valid)
 cdiagnosis(z,idx,m)
 summaries=[]
 for tag,ii in [('scelta',np.isin(r,train)),('verifica',idx),('tutti',r>0),('catalogo',r==0)]:
  for area in areas:
   if tag=='catalogo' and area=='TUTTI':continue
   i=ii & universe(m,area)
   x=z[:,i]
   med=np.median(x[:,:,:,0],axis=1)
   dd=np.quantile(x[:,:,:,1],.9,axis=1)
   crit=(x[:,:,:,1]-x[ri('UNICA'),:,:,1]<=.01000000001).all(axis=2)
   f=np.median(rolling(x[:,:,0,C:],12),axis=1)
   for j,k in enumerate(R):
    d=x[j,:,0,0]-x[ri('UNICA'),:,0,0]
    summaries.append([tag,area,k,i.sum(),*med[j],np.median(q[j,i,0]),np.quantile(x[j,:,0,0],.1),*dd[j],np.sum(crit[j]),np.sum(d>1e-10),np.median(d),np.median(f[j]),np.sum(f[j]>f[ri('UNICA')]+1e-10),np.median(x[j,:,0,2])])
 df=pd.DataFrame(summaries,columns='fase area modello n med cost lag joint senza p10 dd90 ddCost ddLag ddJoint entro1 vince medDiff stabile vince12 ordini'.split());save(df,'ricomposizione.csv')
 lines=[];m=m[idx];a=z[:,idx];l=a[:,:,0,C:]
 pairs=[(n,'UNICA') for n in ['S00','S10','S11','E14','R0','R1','R2','R3','R4','R2senzaC']]+[('S11','S10'),('R1','R0'),('R2','R2senzaC'),('R4','R0')]+[(n,'S11') for n in ['R1','R2','R3','R4']]
 for h in [6,3,12]:
  counts=resample(58,h);bs=np.empty((B+1,2,len(R)));logs=np.ascontiguousarray(l.reshape(-1,58).T)
  for b in range(0,B+1,48):
   panel=np.expm1((counts[b:b+48]@logs).reshape(-1,len(R),len(m))/Y)
   for j,market in enumerate(areas[:2]):
    bs[b:b+len(panel),j]=np.median(panel[:,:,universe(m,market)],axis=2)
  lab=[];cols=[]
  for j,market in enumerate(areas[:2]):
   for n,t in pairs:
    lab.append((market,n+' vs '+t))
    cols.append(bs[:,j,ri(n)]-bs[:,j,ri(t)])
  lines.append(simultaneous(np.stack(cols,axis=1),lab,h))
 save(pd.concat(lines),'test_ricomposizione.csv')
if __name__=='__main__':factorial();extension()
