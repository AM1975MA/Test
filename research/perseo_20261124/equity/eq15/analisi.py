from pathlib import Path
import numpy as np,pandas as pd
T=Path('tmp15');R=Path('eq15')
annual=pd.read_csv(R/'annuali.csv',dtype={'periodo':str})
a=annual.query("conto=='P'");print(a.query("modello=='X'").pivot(index=['partenza','periodo'],columns='ramo',values='rendimento').mul(100).round(2).to_string())
print(a.query("periodo in ['20-26','20-23','24-26']").pivot(index=['partenza','periodo','modello'],columns='ramo',values='cagr').mul(100).round(2).to_string())
M=['UNICA','X','UO'];pr=[];rows=[];bank={};monthly=[]
for tag in ['H','K','C','A']:
 for start in [0,48]:
  u=np.load(T/f'{tag}_P_{start}.npz');j,b,s=u['key'].T
  dt=pd.DatetimeIndex(u['date']);month=dt
  for model in M:
   for sc in [0,3]:
    v=u['nav'][(b==M.index(model))&(s==sc)];assert len(v)==91
    if sc==0:
     for date,bal,ret in zip(month[1:],v[-1,1:],np.diff(np.log(v[-1]))):
      monthly.append([tag,model,start,str(date.to_period('M')-1),bal,np.expm1(ret)])
    for lo,hi,period in ([(0,82,'20-26'),(0,48,'20-23'),(48,82,'24-26')] if not start else [(48,82,'24-26')])+[(i,min(i+12,82),str(2020+i//12)) for i in range(start,82,12)]:
     l,h=lo-start,hi-start;g=v[:,h]/v[:,l];z=g**(365.2425/(month[h]-month[l]).days)-1
     if hi-lo<=12:z=g-1
     bank[tag,model,start,sc,period]=z
     pr.append([tag,model,start,sc,period,z[-1],*np.quantile(z[:90],[.25,.5,.75])])
pd.DataFrame(monthly,columns='ramo modello partenza mese saldo rendimento'.split()).to_csv(R/'mensili.csv',index=False)
pd.DataFrame(pr,columns='ramo modello partenza stress periodo catalogo q25 mediana q75'.split()).to_csv(R/'panieri.csv',index=False)
for (tag,model,start,sc,period),x in bank.items():
 for ref,m in [('H',model),('C',model),(tag,'UNICA')]:
  if (ref,m)==(tag,model):continue
  y=bank[ref,m,start,sc,period];d=x-y
  rows.append([tag,model,ref,m,start,sc,period,d[-1],np.median(d[:90]),sum(d[:90]>1e-10),sum(abs(d[:90])<=1.e-10)])
pd.DataFrame(rows,columns='ramo modello rif strategia partenza stress periodo delta mediana_delta vittorie pari'.split()).to_csv(R/'confronti.csv',index=False)
d=pd.read_csv(R/'mensili.csv');rng=np.random.default_rng(15261223);out=[]
for start,lo,hi in [(0,0,82),(0,0,48),(0,48,82),(48,48,82)]:
 u=d[d.partenza==start].pivot(index='mese',columns=['ramo','modello'],values='rendimento').iloc[lo-start:hi-start]
 lr=np.log1p(u)
 contrasts=[(tag,'X',tag,'UNICA') for tag in 'HKCA']+[(tag,'X',base,'X') for tag,base in [('K','H'),('C','H'),('A','H'),('K','C'),('C','A')]]
 z=np.stack([lr[t,m]-lr[b,r] for t,m,b,r in contrasts],1)
 n=len(z);ix=((rng.integers(n,size=(10000,(n+5)//6,1))+np.arange(6))%n).reshape(10000,-1)[:,:n]
 boot=z[ix].mean(1)*12;mu=z.mean(0)*12;sd=boot.std(0,ddof=1)
 crit=np.quantile(np.max(abs((boot-mu)/np.maximum(sd,1e-10)),axis=1),.95)
 for i,c in enumerate(contrasts):
  a=z[:,i];top=np.argsort(-a)[:3];excl=lr.index!='2026-02'
  out.append([start,lo,hi,*c,mu[i],mu[i]-crit*sd[i],mu[i]+crit*sd[i],np.expm1(a.sum()),np.expm1(a[excl].sum()),np.expm1(a.sum()-a[top].sum()),','.join(lr.index[top])])
pd.DataFrame(out,columns='partenza da a ramo modello rif strategia logann minimo massimo relativo nofeb no3 mesi'.split()).to_csv(R/'incertezza.csv',index=False)
# Serie accessorie, sempre distinte dal conto P
aux=[]
def add(area,tag,model,month,v):
 for i in range(0,len(v)-1,12):
  h=min(len(v)-1,i+12);aux.append([area,tag,model,month[i],month[h],v[h]/v[i]-1])
for area in ['USA','EU','TR']:
 s=np.load('tmp201/D2_'+area+'.npz');ii=s['mesi'][24:];dt=pd.DatetimeIndex(s['dates'])[ii]
 assert s['r'][90]==0
 v=s['nav'][s['pointers'][90],0][:,ii]
 for b,model in enumerate(['UNICA','UO','X']):add(area,'ET201',model,dt,v[b])
for (area,tag,model),g in pd.read_csv('eq13t/mesi.csv').query("scenario=='base' and ramo in ['C','A'] and modello in @M").groupby(['area','ramo','modello']):
 add(area,tag,model,pd.DatetimeIndex(g.data),g.capitale.values)
for phase,g in pd.read_csv('eq14/mesi.csv').query("area=='P' and fase in ['H149','F7','U109','XM','X','AF','AX']").groupby('fase'):
 add('TR-P','EQ14',phase,pd.DatetimeIndex(g.data),g.capitale.values)
pd.DataFrame(aux,columns='area ramo modello dal al rendimento'.split()).to_csv(R/'altre_serie.csv',index=False)
