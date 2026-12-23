from pathlib import Path
import pandas as pd,numpy as np
T=Path('tmp12');R=Path('eq15')
def put(v,f):
 v.to_csv(R/(f+'.csv'),index=False,float_format='%.12g')
tags='SKCAF'
def cat(prefix):
 return pd.concat([pd.read_csv(x) for x in sorted(T.glob(prefix+'*.csv'))],ignore_index=True).replace({'ramo':{'S':'H'}})
au=cat('audit15_');au.loc[au.ramo!='H','max_et201']=np.nan;put(au,'audit')
assert au.conti.sum()==21840 and au.max_nav.max()<1e-5
p=cat('periodi_');put(p,'conti_periodi')
x=p.query('paniere==0').copy()
g=p.query('paniere!=0').groupby(['ramo','conto','origine','modello','dal','al']).agg(mediana=('rendimento','median'),mediana_cagr=('cagr','median')).reset_index()
x=x.merge(g);put(x,'catalogo')
d=pd.DatetimeIndex(np.load('tmp/prices_TR.npz')['dates'])[np.load('tmp11/segnali.npz')['m']]
def arr(t,co,j):
 return np.load(T/f'eq15_{t}{co}{j}.npy')
mt=['UNICA','X','UO'];names=['base','costo','ritardo','congiunto']
st=[];band=[];sens=[];month=[];acct=[]
rng=np.random.default_rng(15261223)
for j in [0,48]:
 m=82-j;years=(d[-1]-d[j]).days/365.2425
 ix=((rng.integers(0,m,(10000,(m+5)//6))[:,:,None]+np.arange(6))%m).reshape(10000,-1)[:,:m]
 weights=np.zeros((10000,m));np.add.at(weights,(np.arange(10000)[:,None],ix),1)
 for co in 'PL':
  v={t.replace('S','H'):arr(t,co,j) for t in tags}
  np.testing.assert_array_equal(v['K'][:,0],v['H'][:,0]);np.testing.assert_array_equal(v['K'][:,2],v['F'][:,2])
  for b,model in enumerate(mt):
   for t,y in v.items():
    u=y[:,b,0];r=u[:,1:]/u[:,:-1]-1
    for i in range(m):month.append([co,d[j].year,t,model,d[i+j].date(),u[-1,i],u[-1,i+1],r[-1,i]])
    for s,sc in enumerate(names):
     z=y[:,b,s];a=(z[:,-1]/10000)**(1/years)-1;rr=z[-1,1:]/z[-1,:-1]-1
     st.append([co,d[j].year,t,model,sc,a[-1],np.median(a[:-1]),np.sqrt(12)*rr.mean()/rr.std(ddof=1),np.sqrt(12)*rr.mean()/np.sqrt(np.mean(np.minimum(rr,0)**2))])
   if co=='L':continue
   for a,b0 in [('H','A'),('H','C'),('K','H'),('K','C'),('K','A'),('C','A')]:
    for s,sc in enumerate(names):
     va=v[a][:,b,s];vb=v[b0][:,b,s]
     delta=(va[:,-1]/10000)**(1/years)-(vb[:,-1]/10000)**(1/years)
     low=hi=loM=hiM=np.nan
     if s==0:
      la,lb=[np.diff(np.log(z),axis=1) for z in [va,vb]]
      boot=np.exp(weights@la.T/years)-np.exp(weights@lb.T/years)
      low,hi=np.quantile(boot[:,-1],[.025,.975]);loM,hiM=np.quantile(np.median(boot[:,:90],axis=1),[.025,.975])
      for label,pos in [('feb26',[73-j]),('tre_migliori',np.argsort((la-lb)[-1])[-3:])]:
       rem=np.setdiff1d(np.arange(m),pos)
       rx,ry=np.expm1(la[-1,rem].sum()/years),np.expm1(lb[-1,rem].sum()/years)
       sens.append([d[j].year,model,a,b0,label,','.join(d[j+i].strftime('%Y-%m') for i in pos),rx,ry,rx-ry])
     band.append([d[j].year,model,sc,a,b0,delta[-1],np.median(delta[:-1]),sum(delta[:-1]>0),sum(delta[:-1]==0),low,hi,loM,hiM])
def tab(rows,cols,f):put(pd.DataFrame(rows,columns=cols.split()),f)
tab(month,'conto origine ramo modello data prima dopo rendimento','mesi91')
tab(st,'conto origine ramo modello scenario cagr mediana_cagr sharpe sortino','stress')
tab(band,'origine modello scenario primo secondo delta mediana_delta vittorie pari inf sup inf_med sup_med','differenze')
tab(sens,'origine modello primo secondo controllo mesi_azzerati cagr1 cagr2 delta','concentrazione')
# Rilettura delle coppie a date allineate EQ13, nessun reinvestimento ipotetico.
pairs=[]
for a,b,mod,k in [('CM','AM',4,'coppie_50'),('C','CM',1,'revisioni_X'),('AM','A',1,'date_X'),('CM','AM',1,'mensile_X')]:
 u,v=[np.load('eq13/'+t+'_P.npz')['nav'].reshape(91,5,4,83)[:,mod,0] for t in [a,b]]
 for i,l in [(0,82),(48,82)]+[(r,min(82,r+12)) for r in range(0,82,12)]:
  pw=365.2425/(d[l]-d[i]).days if l-i>12 else 1
  ca,cb=[(y[:,l]/y[:,i])**pw-1 for y in [u,v]];delta=ca-cb
  pairs.append([k,a,b,d[i].date(),d[l].date(),ca[-1],cb[-1],delta[-1],np.median(delta[:-1]),sum(delta[:-1]>0)])
tab(pairs,'controllo primo secondo dal al valore1 valore2 delta mediana_delta vittorie','coppie')
other=pd.read_csv('eq13t/mesi.csv').query("scenario=='base' and ramo in ('A','C') and modello in @mt")
regions=[]
for (area,t,mo),df in other.groupby(['area','ramo','modello']):
 y=df.sort_values('data').capitale.to_numpy();assert len(y)==83
 for i in range(0,82,12):
  end=min(i+12,82);regions.append([area,t,mo,2020+i//12,end-i,y[end]/y[i]-1])
tab(regions,'area ramo modello anno mesi rendimento','frazionari')
print(au.sum(numeric_only=True))
print(x.query('conto=="P" and modello=="X" and ramo!="F"').pivot(index=['origine','dal','al'],columns='ramo',values='rendimento').mul(100).round(2))
print(x.query('conto=="P" and mesi in [34,82] and (origine==2024 or mesi==82)')[['origine','ramo','modello','finale','cagr','dd','mediana_cagr']].round(5).to_string(index=False))
