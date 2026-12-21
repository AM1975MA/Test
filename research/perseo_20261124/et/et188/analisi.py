"""ET188. Confronti storici appaiati per conto e per intervallo. Non richiede i dati di mercato originari."""
from pathlib import Path
import numpy as np,pandas as pd,sys,json
H=Path(__file__).resolve().parent
T=H.parent/'tmp188';out=H/'out'
M=['USA','EU','TR']
DATE=np.array(json.loads((H/'mesi.json').read_text()),dtype='datetime64[D]').astype(int)
DUR=np.diff(DATE,axis=1)
assert DATE.shape==(3,59)
MONTH=np.array(pd.period_range('2022-01',periods=58,freq='M').astype(str))
def save(df,n):
 df.to_csv(out/n,index=False,float_format='%.12g',compression={'method':'gzip','mtime':0} if str(n).endswith('.gz') else None)
def load8(m):
 z=np.load(T/f'conti_{m}.npz');r=z['r']
 assert len(r)==91 and r[-1]==0 and (r[:-1]==(np.where(np.arange(300)%100>=70)[0]+1)).all()
 a=z['y'];assert a.shape==(91,16,21,4,81)
 assert np.isfinite(a).all()
 np.testing.assert_allclose(np.expm1(a[...,41:75].sum(-1)*365.2425/DUR[M.index(m),24:].sum()),a[...,9],rtol=0,atol=1.e-12)
 np.testing.assert_allclose(np.expm1(a[...,17:75].sum(-1)*365.2425/DUR[M.index(m)].sum()),a[...,0],rtol=0,atol=1.e-12)
 return a.reshape(91,-1,4,81),list(z['names']),list(z['modes']),z['blocchi'],z['scenari']
def ids(names,modes):
 n=len(names)*len(modes)
 return np.repeat(names,len(modes)),np.tile(modes,len(names)),np.arange(n)//len(modes)*len(modes)
def count(x):return x.sum(0)
def med(x):return np.median(x,axis=0)
def screen(y,base,din,full=False):
 c,dd,s=(0,1,17) if full else (9,10,41)
 vals=y[:,:,:,c];loss=y[:,:,:,dd];v=vals[:,:,0];d=vals-vals[:,:1]
 ddx=loss-loss[:,:1]
 risk=ddx.max(2)<=.010000000001
 stress=d[:,:,1:].min(2)>=-1.e-12
 f7=v>=v[:,21:22]-1.e-12
 logs=y[:,:,0,s:75]-y[:,:1,0,s:75]
 rest=logs.sum(2)-np.maximum(np.partition(logs,-3,axis=2)[:,:,-3:],0).sum(2)
 ok=rest>1.e-12
 add=(v>v[:,base]+1.e-12)|(np.arange(len(base))==base)
 one=d[:,:,0]>=.01-1.e-12;half=d[:,:,0]>=.005-1.e-12
 simple=one&risk
 all0=risk&stress&ok&f7
 return dict(oltreUno=count(one),entroRischio=count(risk),unoRischio=count(simple),stress=count(stress),logResiduo=count(ok),almenoF7=count(f7),sopraBase=count(v>v[:,base]+1.e-12),oltreUnoBase=count(v>=v[:,base]+.01-1.e-12),schermoMezzo=count(all0&half),schermoUno=count(all0&one),conAggiunta=count(all0&one&add),maxEccessoDD=med(ddx.max(2)),peggiorStress=med(d[:,:,1:].min(2)),logDopoTre=med(rest))
def group(y,ar,names,modes,sc,market,phase,size):
 n=len(y);tags,md,base=ids(names,modes);din=names.index('DIN')*len(modes)
 assert names[:2]==['UNICA','F7'] and len(modes)==21
 br=dict(area=market,fase=phase,taglia=size,n=n,strategia=tags,modo=md)
 v=y[:,:,0,9];loss=y[:,:,0,10]
 cv=med(v);diff=v-v[:,:1];diffb=v-v[:,base]
 d=screen(y,base,din);f=screen(y,base,din,True)
 data=dict(**br,cagr=cv,deltaU=cv-cv[0],deltaDIN=cv-cv[din],deltaBase=cv-cv[base],appU=med(diff),appBase=med(diffb),vinceU=count(diff>1e-12),perdeU=count(diff< -1e-12),perdeBase=count(diffb< -1e-12),vinceDIN=count(v>v[:,din:din+1]+1e-12),p10=np.quantile(v,.10,axis=0),dd=med(loss),dd90=np.quantile(loss,.9,axis=0),ddMax=loss.max(0),ordini=med(y[:,:,0,11]),deltaOrdini=med(y[:,:,0,11]-y[:,base,0,11]),rotazione=med(y[:,:,0,12]),commissioni=med(y[:,:,0,13]),stop=med(y[:,:,0,14]),attivazioni=med(y[:,:,0,75]),totAzioni=count(y[:,:,0,75]),difese=count(y[:,:,0,76]),pesi=count(y[:,:,0,77]),segnali=count(y[:,:,0,80]),**d,cagr58=med(y[:,:,0,0]),dd90_58=np.quantile(y[:,:,0,1],.9,0),entro58=f['entroRischio'],passa58=f['conAggiunta'])
 for j,k in enumerate(sc[1:],1):
  u=med(y[:,:,j,9]);data[k]=u;data[k+'U']=u-u[0];data[k+'B']=u-u[base]
  data['dd90_'+k]=np.quantile(y[:,:,j,10],.90,axis=0)
  data['rischio_'+k]=count(y[:,:,j,10]<=y[:,:1,j,10]+.010000000001)
 a=pd.DataFrame(data)
 if size not in [0,100]:return a,None
 z=y[:,:,0,41:75];span=DUR[ar,24:]
 roll=dict(br)
 for start,end,yr in [(0,12,2024),(12,24,2025),(24,34,2026)]:roll['r'+str(yr)]=med(np.expm1(z[:,:,start:end].sum(-1)))
 for w in (12,24):
  buf=[]
  for t in range(35-w):
   buf.append(med(np.expm1(z[:,:,t:t+w].sum(-1)*365.2425/span[:,t:t+w].sum(-1)[:,None])))
  u=np.array(buf)
  for b,ref in [('U',np.zeros(len(base),int)),('B',base),('DIN',np.full(len(base),din))]:
   roll[f'vince{w}{b}']=count(u-u[:,ref]>1e-12);roll[f'perde{w}{b}']=count(u-u[:,ref]<-1e-12)
 for b,ref in [('U',np.zeros(len(base),int)),('B',base),('DIN',np.full(len(base),din))]:
  delta=(z-z[:,ref]).mean(0);order=np.argsort(-delta,axis=1,kind='stable')
  for nm in (1,3):
   ranks=np.argsort(order,axis=1);skip=(ranks<nm)&(delta>1e-12)
   keep=(~skip).astype(float);rate=365.2425/(span@keep.T)
   x=med(np.expm1((z*keep).sum(-1)*rate));p=med(np.expm1((z[:,ref]*keep).sum(-1)*rate))
   roll[f'senza{nm}{b}']=x-p
   if nm==3:roll['mesi'+b]=[' '.join(MONTH[24:][l]) for l in skip]
 return a,pd.DataFrame(roll)
def run(m):
 if m!='TUTTI':
  y,n,k,b,sc=load8(m);ar=np.full(91,M.index(m))
  cols='piani mono avvisiO7 diversa azzerato inattivo giaPesante disponibili'.split()
  res=[]
  for label,sl in [('verifica',slice(90)),('catalogo',slice(90,None))]:
   tab=pd.DataFrame(b[sl].sum(0),columns=cols);tab.insert(0,'strategia',n);tab.insert(0,'fase',label)
   tab['attivate']=y[sl,k.index('O_7')::len(k),0,75].sum(0).astype(int);tab['altro']=tab.disponibili-tab.attivate
   assert (tab.altro>=0).all()
   res.append(tab)
  save(pd.concat(res),'vincoli_'+m+'.csv')
  groups=[('verifica',0,slice(90)),('catalogo',100,slice(90,None))]+[('verifica',40+20*i,slice(30*i,30*i+30)) for i in range(3)]
 else:
  lst=[load8(j) for j in M];_,n,k,_,sc=lst[0]
  y=np.concatenate([q[0][:-1] for q in lst]);ar=np.repeat(np.arange(3),90)
  groups=[('verifica',0,slice(None))]
 summary=[];time=[]
 for label,size,sl in groups:
  v,g=group(y[sl],ar[sl],n,k,sc,m,label,size)
  summary.append(v)
  if g is not None:time.append(g)
 a=pd.concat(summary);t=pd.concat(time)
 save(a,'conto_'+m+'.csv.gz');save(t,'tempo_'+m+'.csv.gz')
 if m=='TR':
  for label in ('verifica','catalogo'):
   s=a[(a.fase==label)&a.taglia.isin([0,100])];w=t[t.fase==label];assert np.array_equal(s.modo,w.modo)
   s=s[['strategia','modo','cagr','deltaU','deltaBase','vinceU','dd90','entroRischio','conAggiunta','joint','cagr58','attivazioni']].copy()
   s['senzaTreU']=w.senza3U.to_numpy();s['senzaTreBase']=w.senza3B.to_numpy()
   save(s[s.modo.isin(['base','O_7','PO_7','P_7','O_nat','PO_nat','P_nat'])],'sintesi_'+label+'.csv')
   print(label,s.conAggiunta.sum(),flush=True)
if __name__=='__main__':
 for m in (sys.argv[1:] or M+['TUTTI']):run(m)
