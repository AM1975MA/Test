"""Intervalli appaiati per la famiglia registrata. Ricalcolabili dai soli archivi W21."""
import numpy as np,pandas as pd
from pathlib import Path
w=Path('W21');p=w/'privato'
df=pd.read_csv(p/'conti.csv',float_precision='round_trip')
fits=pd.read_csv(p/'fit.csv',float_precision='round_trip')
areas=['TR','USA','EU'];gs=['FULL']+[f'{i:02}{j}' for i in range(1,16) for j in 'AB']
labs=['L%02d'%j for j in range(8,15)]
cmp=[(k,'D') for k in labs]+[('T','M'+k[1:]) for k in labs]+[('T',k) for k in ['R','R010','D','XD101']]
names=list(dict.fromkeys([k for pair in cmp for k in pair]))
def save(a,fn,cols=None):
 if cols:a=pd.DataFrame(a,columns=cols.split())
 a.to_csv(w/(fn+'.csv'),index=False,float_format='%.10g')
 return a
assert not df.duplicated(['area','gruppo','scenario','metodo']).any() and len(df)==93*(3*19+16)
assert len(fits)==93*34*7 and fits.distanza.min()>=18
assert df.erroreNAV.max()<1.e-6 and df.cassaMin.min()>-1.e-6
print('Conti esterni',len(df),'massimo errore di saldo',df.erroreNAV.max(),'cassa minima',df.cassaMin.min())
print('Decisioni layer',len(fits),'tagli',len(fits)//7,'attesa minima',fits.distanza.min())
summary=[];contr=[];fr=[]
for (area,sc),z in df.groupby(['area','scenario']):
 a=z[z.gruppo!='FULL'];ref=a[a.metodo=='R'].set_index('gruppo');cat=z[z.gruppo=='FULL'].set_index('metodo')
 for name,v in a.groupby('metodo'):
  b=v.set_index('gruppo').loc[ref.index];c=cat.loc[name];assert len(b)==30
  diff=b.CAGR-ref.CAGR;draw=b.maxDD-ref.maxDD
  summary.append([area,sc,name,c.CAGR,c.maxDD,b.CAGR.median(),b.CAGR.quantile(.1),b.CAGR.min(),sum(b.CAGR<0),b.maxDD.median(),b.maxDD.min(),diff.median(),draw.median(),sum(diff>1e-8),sum(draw>1e-8),sum((diff>1e-8)&(draw>1e-8)),b.Sharpe.median(),b.vol.median(),b.ordini.median(),b.costi.median(),b.stop.median(),b.anno24.median(),b.anno25.median(),b.anno26.median()])
 for x,y in cmp:
  v=a[a.metodo==x].set_index('gruppo').loc[ref.index];r=a[a.metodo==y].set_index('gruppo').loc[ref.index]
  u=v.CAGR-r.CAGR;b=v.maxDD-r.maxDD
  contr.append([area,sc,x,y,u.median(),u.quantile(.1),sum(u>1e-8),sum(u.abs()<=1e-8),sum(u<-1e-8),b.median(),sum(b>1e-8),sum((u>1e-8)&(b>1e-8)),(v.Sharpe-r.Sharpe).median(),(v.ordini-r.ordini).median(),(v.costi-r.costi).median(),cat.loc[x].CAGR-cat.loc[y].CAGR,cat.loc[x].maxDD-cat.loc[y].maxDD])
save(summary,'risultati','area scenario metodo catalogo maxDD_catalogo mediana p10 minimo perdite maxDD_mediano maxDD_peggiore delta_R delta_DD_R batte_R difende_R entrambi Sharpe volatilita ordini costi stop anno24 anno25 anno26')
c=save(contr,'confronti','area scenario variante riferimento deltaCAGR p10_delta meglio pari peggio deltaDD difende entrambi deltaSharpe deltaOrdini deltaCosti deltaCat deltaDDCat')
save(df.query("gruppo=='FULL'"),'cataloghi')
fits['campo']=np.where(fits.gruppo=='FULL','catalogo','panieri')
for (a,h,k),f in fits.groupby(['area','campo','layer']):
 change=f.sort_values(['gruppo','mese']).groupby('gruppo').scelta.diff().fillna(0).ne(0)
 for j in range(4 if k in ['L12','L13'] else 3):
  fr.append([a,h,k,len(f),j,(f.scelta==j).sum(),change.sum(),(f['u'+str(j)]-f.u0).median(),(f['u'+str(j)]-f.u0).max()])
save(fr,'tarature','area ambito layer decisioni opzione frequenza cambi_layer margine_mediano margine_massimo')
rng=np.random.default_rng(20261228)
idx=((rng.integers(0,34,(10000,6,1))+np.arange(6))%34).reshape(-1,36)[:,:34]
C=np.stack([np.bincount(v,minlength=34) for v in idx])
reps=[];cells=[];totalpref=0;periods=[];lic=[];trace=[]
for area in areas:
 series=[]
 for group in gs:
  with np.load(p/(group+'_'+area+'.npz')) as file:
   st=int(file['start']);d=pd.DatetimeIndex(file['dates']);mo=file['month']
   m=d[st+mo];years=(m[-1]-m[0]).days/365.2425
   series.append(np.stack([np.diff(np.log(file[n][mo])) for n in names]))
   totalpref+=int(file['n_pref'])
   if group=='FULL':
    for n in names:
     for date,s in zip(m,file[n][mo]):trace.append([area,n,str(date.date()),s])
 arr=np.stack(series,axis=1)
 assert arr.shape==(19,31,34)
 ix=np.arange(34);dur=np.diff(m.values).astype('timedelta64[D]').astype(float)
 def annual(a,days):return np.expm1(a.sum(-1)*(365.2425/days.sum()))*100
 ori=annual(arr,dur)
 boot=np.expm1((arr@C.T)/years)*100
 for x,y in cmp:
  i=names.index(x);j=names.index(y)
  v=ori[i]-ori[j];b=boot[i]-boot[j]
  base=c.query("area==@area and scenario=='base' and variante==@x and riferimento==@y").iloc[0]
  np.testing.assert_allclose([v[0],np.median(v[1:])],[base.deltaCat,base.deltaCAGR],rtol=0,atol=1.e-9)
  for kind,subset in [('panieri',slice(1,None)),('catalogo',slice(0,1))]:
   theta=np.median(v[subset]);reps.append(np.median(b[subset],axis=0));cells.append([area,kind,x,y,theta])
   # Togliere un mese comune alla volta senza ristima. Identificare il caso peggiore e il migliore.
   ex=[]
   for k in ix:
    keep=ix!=k
    sc=annual(arr[[i,j],subset,:][:,:,keep],dur[keep])
    ex.append(np.median(sc[0]-sc[1]))
   without=annual(arr[[i,j],subset,:24],dur[:24])
   periods.append([area,kind,x,y,theta,np.median(without[0]-without[1]),min(ex),str(m[np.argmin(ex)].date())[:7],max(ex),str(m[np.argmax(ex)].date())[:7],sum(np.array(ex)>1e-8)])
   for k,dt in enumerate(m[:-1]):
    v0=100*np.expm1(arr[i,subset,k]);v1=100*np.expm1(arr[j,subset,k])
    lic.append([area,kind,x,y,str(dt.date())[:7],np.median(v0-v1),np.sum(v0>v1+1e-8),np.sum(v0<v1-1e-8)])
assert len(cells)==108
arr=np.array(reps);theta=np.array([v[-1] for v in cells]);se=arr.std(axis=1,ddof=1)
nonzero=se>1.e-10
Z=np.abs((arr[nonzero]-theta[nonzero,None])/se[nonzero,None])
q=np.quantile(Z.max(0),.95)
for r,s in zip(cells,se):
 a=r[-1];r.extend([s,a-q*s if s>1e-10 else np.nan,a+q*s if s>1e-10 else np.nan,q])
res=save(cells,'intervalli','area campo variante riferimento delta dev inf sup soglia')
save(periods,'periodi','area campo variante riferimento delta senza2026 minimo_omissione mese_tolto_min massimo_omissione mese_tolto_max omissioni_positive')
save(lic,'mensili','area campo variante riferimento mese scarto_mensile vincenti perdenti')
save(trace,'curve','area metodo data saldo')
print('Parità di NAV e ordini con W20 sui quattro controlli',93*3*4,'verifiche di prefisso sui conti',totalpref)
print('Contrasti',len(cells),'senza variazione nel ricampionamento',sum(~nonzero),'quantile',q)
print('Intervalli che escludono lo zero')
print(res[(res['inf']>0)|(res['sup']<0)].to_string(index=False))
