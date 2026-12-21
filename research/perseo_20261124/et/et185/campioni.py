"""Lettura separata dei panieri e dei cataloghi. Inferenza con mesi condivisi."""
from scelta import *
SCEN=['base','cost','lag','joint']
DATE=calend()
GIORNI=np.diff(DATE,axis=1)
MESI=np.array(pd.period_range('2022-01',periods=58,freq='M').astype(str))
IDX=NOMI.index
SCELTE=json.loads((OUT5/'scelte.json').read_text())
NBOOT=4000
PASSI='CH/C0 CK/CH CK/P CK/V G0/CK G1/G0 DIN/G1 DIN/FAV DIRETTO/G1 R2/R2dal24'.split()
CONTI=[k+'/R3' for k in NOMI[1:]]+PASSI
def sigillo():
 for k,v in SCELTE['sha256'].items():assert sha(OUT5.parent/k)==v,k
def leggi(tipo):
 f=[np.load(TMP/f'{tipo}_{fase}.npz') for fase in ('train','valid')]
 key='y' if 'conti' in tipo or 'raw' in tipo else 'x'
 r=np.concatenate([a['r'] for a in f])
 assert (r[-1]==0 and len(set(r))==301 and r.max()==300 and ((r[:210]-1)%100<70).all())
 return np.concatenate([a[key] for a in f]),r
def indici(r):
 return np.repeat(r,3),np.tile(np.arange(3),len(r))
def gruppi(rs,ar,taglie=False):
 for fase,flag in [('verifica',(rs>0)&((rs-1)%100>=70)),('catalogo',rs==0),('scelta',(rs>0)&((rs-1)%100<70)),('tutti',rs>0)]:
  for a in (AREE if fase=='catalogo' else ['TUTTI','ESTERI']+AREE):
   loc=flag&((ar<2) if a=='ESTERI' else ((ar>=0) if a=='TUTTI' else (ar==AREE.index(a))))
   yield fase,a,100 if fase=='catalogo' else 0,loc
   if taglie and fase!='catalogo':
    for k in range(3): yield fase,a,40+20*k,loc&((rs-1)//100==k)
def campiona(h,n=34):
 rng=np.random.default_rng(20261221+h)
 idx=(rng.integers(0,n,(NBOOT,(n+h-1)//h,1))+np.arange(h))%n
 idx=idx.reshape(NBOOT,-1)[:,:n]
 counts=np.zeros((NBOOT,n));np.add.at(counts,(np.arange(NBOOT)[:,None],idx),1.)
 assert (counts.sum(1)==n).all()
 return np.vstack([np.ones(n),counts])
def banda(d,names,h):
 # asse 0 = osservato, poi 4.000 simulazioni. Assi 1 e 2 indicano le due popolazioni e i contrasti.
 assert d.shape==(NBOOT+1,2,len(names)) and np.isfinite(d).all()
 obs=d[0];sim=d[1:];sd=sim.std(axis=0,ddof=1);ok=sd>1e-12
 mx=(np.abs(sim-obs)/np.where(ok,sd,np.inf)).max(axis=(1,2))
 q=np.quantile(mx,.95,method='higher');ind=np.quantile(sim,[.025,.975],axis=0)
 rows=[]
 for i,a in enumerate(['TUTTI','TR']):
  for j,k in enumerate(names):
   v=obs[i,j];s=sd[i,j];l=u=p=np.nan
   if ok[i,j]:
    l,u=v-q*s,v+q*s
    p=(1+np.sum(mx>=abs(v)/s))/(NBOOT+1)
   rows.append([a,h,k,v,s,*ind[:,i,j],l,u,p,q,ok[i,j],len(names)*2,ok.sum()])
 return pd.DataFrame(rows,columns='area blocco contrasto delta se q025 q975 lo95 hi95 pMax critico variabile famiglia attivi'.split())
def bootconto(val,m):
 a,b=np.array([[IDX(n) for n in x.split('/')] for x in CONTI]).T
 x=val[:,:,0,41:]
 rate=365.2425/(DATE[m,58]-DATE[m,24])
 z=np.ascontiguousarray((x*rate[:,None,None]).reshape(-1,34).T)
 out=[]
 for h in (6,3,12):
  freq=campiona(h);med=[]
  for chunk in np.array_split(freq,60):
   g=np.expm1((chunk@z).reshape(len(chunk),len(m),len(NOMI)))
   med.append(np.stack([np.median(g,1),np.median(g[:,m==2],1)],axis=1))
  med=np.concatenate(med)
  for j,loc in enumerate([m>=0,m==2]):
   np.testing.assert_allclose(med[0,j],np.median(val[loc,:,0,9],0),atol=2e-14,rtol=0)
  out.append(banda(med[:,:,a]-med[:,:,b],CONTI,h))
 save(pd.concat(out),'bande_conto.csv')
def durate(x,m,keep):
 return np.expm1(x[:,:,keep].sum(2)*365.2425/GIORNI[m,24:][:,keep].sum(1)[:,None])
def righe(out,info,**col):
 d=pd.DataFrame({'modello':NOMI,**col})
 for k,v in zip(['fase','area','taglia','n'],info):d[k]=v
 out.append(d)
def med(g):return np.median(g,axis=0)
def diffmed(g):return med(g)-med(g)[0]
def riepilogo():
 sigillo()
 data,r=leggi('conti');raw,r0=leggi('raw');assert (r==r0).all()
 y=data.reshape(-1,len(NOMI),4,75);raw=raw.reshape(-1,len(NOMI),3);rs,ar=indici(r)
 valid=(rs>0)&((rs-1)%100>=70)
 bootconto(y[valid],ar[valid])
 np.testing.assert_allclose(y[ar==0,:,0,9],raw[ar==0,:,0],rtol=0,atol=1.e-12)
 allout={k:[] for k in ['economia','attriti','limiti','anni','finestre','mesi_esclusi','senza_D2','temporali']}
 for fase,area,tag,loc in gruppi(rs,ar,True):
  a=y[loc];m=ar[loc];n=len(a);info=(fase,area,tag,n)
  def add(key,**kw):righe(allout[key],info,**kw)
  b=a[:,:,0,:];log=b[:,:,17:];x=log[:,:,24:]
  for per,c,d in [(34,9,10),(58,0,1)]:
   g=b[:,:,c];dd=b[:,:,d];dg=g-g[:,[0]]
   dd4=a[:,:,:,d]
   add('economia',mesi=per,med=med(g),p10=np.quantile(g,.1,0),dd90=np.quantile(dd,.9,0),ddMax=dd.max(0),
       diffMed=diffmed(g),medDiff=med(dg),batteR3=(dg>1e-12).sum(0),pariR3=(abs(dg)<=1e-12).sum(0),oltre1pp=(dg>=.01).sum(0),
       ordini=med(b[:,:,11 if per==34 else 2]),rotazione=med(b[:,:,12 if per==34 else 5]),costi=med(b[:,:,13 if per==34 else 4]),stop=med(b[:,:,14 if per==34 else 3]))
   if tag not in [0,100]:continue
   for si,sc in enumerate(SCEN):
    g=a[:,:,si,c];dd=dd4[:,:,si]
    add('attriti',mesi=per,scenario=sc,med=med(g),p10=np.quantile(g,.1,0),dd90=np.quantile(dd,.9,0),diffMed=diffmed(g),
        batteR3=(g-g[:,[0]]>1e-12).sum(0),medDiff=med(g-g[:,[0]]),varBase=med(g)-med(b[:,:,c]))
   for ref in ['UNICA','R3']:
    z=dd4-dd4[:,[IDX(ref)],:];passa=z<=.01+1e-12
    add('limiti',mesi=per,ref=ref,tutti4=passa.all(2).sum(0),peggiore=z.max((0,2)),
        **{sc:passa[:,:,si].sum(0) for si,sc in enumerate(SCEN)})
  if tag not in [0,100]:continue
  ra=raw[loc];g=ra[:,:,0]
  add('senza_D2',med=med(g),dd90=np.quantile(ra[:,:,1],.9,0),diffMed=diffmed(g),medDiff=med(g-g[:,[0]]),
      deltaD2=med(g)-med(b[:,:,9]),modificati=(abs(g-b[:,:,9])>1e-10).sum(0),med58=med(ra[:,:,2]),deltaD258=med(ra[:,:,2])-med(b[:,:,0]))
  for k in range(0,58,12):
   t=log[:,:,k:k+12];g=np.expm1(t.sum(2))
   add('anni',anno=2022+k//12,mesi=t.shape[2],med=med(g),diffMed=diffmed(g),medDiff=med(g-g[:,[0]]),batteR3=(g>g[:,[0]]+1e-12).sum(0))
   if k>=36 and fase in ['verifica','catalogo']:
    year=str(2022+k//12)
    for criterio,nome in SCELTE['temporali'][year].items():
     j=IDX(nome);allout['temporali'].append(pd.DataFrame([dict(fase=fase,area=area,n=n,anno=year,mesi=t.shape[2],criterio=criterio,modello=nome,med=med(g)[j],diffMed=diffmed(g)[j],batteR3=(g[:,j]>g[:,0]+1e-12).sum())]))
  for l in [12,24]:
   roll=rolling(b,l,0);vals=med(roll)
   for k in range(roll.shape[-1]):
    g=roll[:,:,k]
    add('finestre',mesi=l,inizio=MESI[k],fine=MESI[k+l-1],primaria=k>=24,med=vals[:,k],diffMed=vals[:,k]-vals[0,k],
        batteR3=(g>g[:,[0]]+1e-12).sum(0),medDiff=med(g-g[:,[0]]))
  if fase not in ['verifica','catalogo','tutti']:continue
  imp=(x-x[:,[0]]).mean(0)
  for i in range(34):
   g=durate(x,m,np.arange(34)!=i)
   add('mesi_esclusi',tipo='singolo',esclusi=MESI[24+i],effettoLog=imp[:,i],med=med(g),diffMed=diffmed(g),medDiff=med(g-g[:,[0]]))
  for q in [1,3]:
   om=np.argsort(-imp,axis=1,kind='stable')[:,:q];rows=[]
   for j,ii in enumerate(om):
    g=durate(x[:,[0,j]],m,~np.isin(np.arange(34),ii))
    rows.append([','.join(MESI[24+ii]),imp[j,ii].sum(),med(g)[1],diffmed(g)[1],med(g[:,1]-g[:,0])])
   add('mesi_esclusi',tipo='top'+str(q),**dict(zip(['esclusi','effettoLog','med','diffMed','medDiff'],zip(*rows))))
 for name,rows in allout.items():
  df=pd.concat(rows,ignore_index=True)
  save(df,name+('.csv.gz' if name in ['economia','finestre','mesi_esclusi','attriti'] else '.csv'))
if __name__=='__main__':riepilogo()
