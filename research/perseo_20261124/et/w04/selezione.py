"""Calcola le coppie per ogni prefisso, senza accesso ai conti."""
from pathlib import Path
import numpy as np,pandas as pd,sys,re,warnings,hashlib
sys.path.insert(0,'W03')
from ranking import feature,rank
warnings.filterwarnings('ignore',category=RuntimeWarning)
D=Path('W04');F=Path('inputs/Perseo_F29/frozen')
geos={'US':r'\b(usa|us|united states|s&p 500|nasdaq|russell|dow jones industrial|north america)\b','asia':r'asia|korea|japan|pacific|taiwan|china|india\b|hong kong|australia','latam':r'brazil|mexico|latin america','africa':r'africa|middle east|saudi','EM':r'\bem\b|emerging|frontier','mondo':r'world|global|acwi|all.country','EU':r'\beu\b|euro|stoxx|\bemu\b|italy|france|italia|german|swiss|switzerland|spain|ftse 100|\bdax\b|\buk\b|nordic|netherlands|poland|scandinavia'}
sectors={'finanza':r'financ|bank|banche|insur|assicur','immobili':r'reit|property|real estate|immobili','salute':r'health|pharma|biotech|medic','tecnologia':r'technolog|tecnolog|software|semicond|robot|cyber|artificial intel|internet|cloud|digital|comput|automation','energia':r'energ|oil|gas |petrol|wti|brent|uranium|hydrogen|solar','materiali':r'mater[ií]|metal|mining|miners|gold|silver|basic resour|platinum|copper|palladium|chemical|oro fisico','industria':r'industrials|defen|aerospace|difesa|transport|construction|infrastructure','comunicazione':r'telecom|media\b|communication','servizi':r'utilities|water','consumi':r'consumer|food|beverage|household|travel|auto\b|retail|luxury|leisure|staples','agricoltura':r'agricult|corn|grain|wheat'}
sx={'XLK':'tecnologia','XLF':'finanza','XLE':'energia','XLV':'salute','XLI':'industria','XLY':'consumi','XLP':'consumi','XLU':'servizi','XLB':'materiali','IHI':'salute','IYT':'industria','XRT':'consumi','GLD':'materiali','SLV':'materiali','IAU':'materiali','PPLT':'materiali','DBB':'materiali','CPER':'materiali','PALL':'materiali','USO':'energia','DBO':'energia','USL':'energia','BNO':'energia','UNG':'energia','DBA':'agricoltura','CORN':'agricoltura'}
def metadata(m,names):
 p=pd.read_csv(F/'project/u91/risultati/panieri_attivi.csv.gz').query('market==@m').set_index('ticker').loc[names].fillna('')
 if m=='TR':fam=pd.read_csv(F/'project/u64/results/CATALOGO_TR.csv').set_index('isin').family
 else:fam=pd.read_csv(D/'famiglie.csv').query('market==@m').set_index('ticker').family
 def tag(x,d):return next((k for k,v in d.items() if re.search(v,x.lower().replace('_',' '))),'')
 z=[]
 for k,r in p.iterrows():
  f=str(fam.get(k,'')).lower().split(' |')[0].strip()
  if f in (k.lower(),'nan','none',''):f=''
  name=str(r.motivo)+' '+f
  sector=sx.get(k,tag(str(r.gruppo)+' '+name,sectors)) if m=='USA' else tag(str(r.gruppo)+' '+name,sectors)
  geo=tag(name,geos)
  if m!='TR' and r.esposizione=='COMMODITY': geo=''
  elif m=='USA' and r.esposizione=='USA':geo='US'
  elif m=='EU' and r.esposizione=='EUROPE':geo='EU'
  z.append([geo,sector,f])
 return np.array(z,object)
def residual(y,base):
 good=np.isfinite(y)&np.isfinite(base)
 if good.sum()<75:return np.full_like(y,np.nan)
 b=base[good];t=y[good];b=b-b.mean()
 z=np.full_like(y,np.nan);z[good]=(t-t.mean())-b*(b@t)/max(b@b,1.e-12)
 return z
def corr(a,b,k):
 ok=np.isfinite(a)&np.isfinite(b)
 if ok.sum()<k:return np.nan
 x=a[ok];y=b[ok];x=x-x.mean();y=y-y.mean()
 return (x@y)/np.sqrt((x@x)*(y@y))
def models(x,h,top,meta,bm,mu):
 # x indicizzata fino a h-1. Prezzi log. Idoneità W03.
 assert len(x)==h and h>=253
 r=np.diff(x[-253:],axis=0);v=r[-126:];bench=v[:,bm]
 S=meta[:,1];out={};i=top[0];b=top[1]
 def first(mask):return next((j for j,y in zip(top[1:],mask) if y),b)
 out['R']=b
 info={};A=r[:,i]
 for w,k in [(21,15),(63,45),(126,90),(252,180)]:
  key='C'+str(w);rho=np.array([corr(A[-w:],r[-w:,j],k) for j in top[1:]])
  out[key]=first(rho<.8);info[key]=rho
 neg=bench<0
 out['calo']=first([corr(v[neg,i],v[neg,j],30)<.8 for j in top[1:]])
 pm={};ps={};done=[]
 for j in top:
  pm[j]=residual(v[:,j],bench)
  ps[j]=pm[j]
  peers=np.flatnonzero(S==S[j]) if S[j] else []
  peers=np.array([t for t in peers if t not in top],int)
  if len(peers):
   a=v[:,peers];sec=np.nanmean(a,1);sec[np.isfinite(a).sum(1)<2]=np.nan
   extra=residual(pm[j],residual(sec,bench))
   if np.isfinite(extra).sum()>=90:ps[j]=extra;done.append(j)
 for k,arr in [('mercato',pm),('residuo',ps)]:
  out[k]=first([corr(arr[i],arr[j],90)<.8 for j in top[1:]])
 masks=[]
 for k,s in enumerate(['geo','settore','famiglia']):
  valid=(meta[i,k]!='')&(meta[top[1:],k]!='')&(meta[i,k]!=meta[top[1:],k])
  out[s]=first(valid);masks.append(valid)
 out['tutti']=first(np.all(masks,axis=0))
 for z in [5,10,20]:
  scores=mu[top[1:]]-z/1000*np.maximum(0,np.nan_to_num(info['C63'],nan=1.))
  out['J'+str(z)]=top[1:][np.argmax(scores)]
 return out,[int(i in done),len(done),*[int(y.any()) for y in masks],int(np.all(masks,axis=0).any()),np.isfinite(info['C252']).sum(),info['C63'][0],corr(A[-63:],r[-63:,out['C63']],45)]
def fit(x,hist,hs):
 # Inserire i target solo quando sono scaduti e fuori dall'embargo.
 todo=[];acc=[];data=[];logs=[]
 for h in hs:
  while todo and todo[0][0]+26<=h:
   j,ok,B=todo.pop(0)
   assert j+21<=h-5
   y=x[j+21]-x[j];keep=ok&np.isfinite(y)
   if keep.sum()<=10:continue
   b=B[keep];b=b-b.mean(0);t=np.clip(y[keep],-.20,.20)
   acc.append((j,b.T@b/len(b),b.T@rank(y[keep])/len(b),b.T@(t-t.mean())/len(b)))
  ok,B,_=feature(x[h-127:h]);todo.append((h,ok,B))
  if len(acc)<12:continue
  M,q,u=[np.mean([a[j] for a in acc],0) for j in [1,2,3]]
  G=M+.1*np.eye(9);s=B@np.linalg.solve(G,q);mu=B@np.linalg.solve(G,u)
  top=np.argsort(-np.where(ok,s,-np.inf),kind='stable')[:10]
  assert ok[top].all()
  data.append((h,top,mu));logs.append([h,len(acc),acc[-1][0]+21,h-acc[-1][0]-21,hashlib.sha256(np.c_[s,mu].tobytes()).hexdigest()])
 return data,logs
def generate(m):
 z=np.load(F/f'corrette/{m}.npz');d=pd.DatetimeIndex(z['dates']);x=np.log(z['close']);nm=z['names']
 assert d.is_unique and d.is_monotonic_increasing
 bm=pd.Index(nm).get_loc(str(np.load('tmp12/prices_'+m+'.npz')['bm'].item()))
 ix=np.flatnonzero(~d.to_period('M').duplicated())+1
 hs=ix[(d[ix]>='2020-01-02')&(d[ix]<'2026-11-02')];assert len(hs)==82
 meta=metadata(m,nm);pd.DataFrame(meta,index=nm,columns=['geo','settore','famiglia']).to_csv(D/f'etichette_{m}.csv')
 data,logs=fit(x[:hs[-1]],None,hs);rows=[];cover=[];aud=[];rng=np.random.default_rng(42)
 for (h,top,mu),lg in zip(data,logs):
  pairs,cov=models(x[:h],h,top,meta,bm,mu);day=d[h].date()
  for k,j in pairs.items():rows.append([m,day,k,top[0],j,nm[top[0]],nm[j]])
  cover.append([m,day,*cov])
  if h>=hs[27]:
   for test in (['taglio','futuro'] if np.where(hs==h)[0][0]%6==3 else ['taglio']):
    y=x[:h].copy() if test=='taglio' else x.copy()
    if test=='futuro':y[h:]=rng.normal(5,2,y[h:].shape)
    ref,check=fit(y,None,hs[hs<=h]);j,ids,et=ref[-1]
    assert check[-1]==lg and np.array_equal(ids,top)
    assert models(y[:h],h,ids,meta,bm,et)[0]==pairs
    aud.append([m,day,test,d[h-1].date(),lg[1],d[lg[2]].date(),lg[3],0])
 p=pd.DataFrame(rows,columns='area data metodo a b primo secondo'.split())
 ref=pd.read_csv('W03/candidati_'+m+'.csv')
 for method,label in [('R','R10L'),('C63','R10C')]:
  assert np.array_equal(p[p.metodo==method][['a','b']].values,ref[ref.id==label][['a','b']].values)
 p.to_csv(D/f'piani_{m}.csv',index=False)
 pd.DataFrame(aud,columns='area data prova chiusura gruppi ultimo_esito gap errori'.split()).to_csv(D/f'audit_{m}.csv',index=False)
 pd.DataFrame(cover,columns='area data proxy_primo count_proxy op_geo op_settore op_famiglia op_tutti validi252 rho_R rho_C'.split()).to_csv(D/f'copertura_{m}.csv',index=False)
 pd.DataFrame(logs,columns='h gruppi ultimo_esito gap hash'.split()).to_csv(D/f'fit_{m}.csv',index=False)
 print(m,len(p),len(aud),flush=True)
if __name__=='__main__':
 for m in sys.argv[1:]:generate(m)
