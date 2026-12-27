import pandas as pd,numpy as np,sys
from pathlib import Path
import segnali as s
B=s.B
rows=[];cases=[];mths=[];au=[];checks=[];allcounts=[];evt=[]
def verify(m):
 s.init(m)
 date=s.d[s.a:s.b+1];n=len(date);years=(date[-1]-date[0]).days/365.2425
 prior=pd.read_csv(B/f'{m}_interni.csv')
 scores=prior.groupby(['formazione','modello']).score.min().unstack()[s.codes]
 dec=pd.read_csv(B/f'{m}_scelte.csv.gz')
 assert (prior.limite<prior.formazione).all() and (dec.limite<dec.formazione).all()
 for lab,pool in [('WF',s.codes),('WF_liq',[x for x in s.codes if x[1:]=='R000']),('WF_rev',[x for x in s.codes if x[2:]=='000'])]:
  assert list(dec[dec.selettore==lab].scelta)==list(scores[pool].idxmax(axis=1))
 for add in ['','coda_']:
  tag=f'{m}_{add}';h=pd.read_csv(B/(f'{m}_coda.csv' if add else f'{m}_conti.csv'))
  v=np.load(B/f'{tag}nav.npz')
  mov=pd.read_csv(B/f'{tag}ordini.csv.gz',float_precision='round_trip')
  maxerr=0;mincash=1e9
  for r in h.itertuples():
   name=r.modello;sc=r.scenario;nv=v[name+'_'+sc]
   f=mov[(mov.modello==name)&(mov.scenario==sc)]
   k=f.k.to_numpy();j=f.j.to_numpy();u,cols=np.unique(j,return_inverse=True)
   q=np.zeros((n,len(u)));cash=np.zeros(n);cash[0]=10000
   np.add.at(q,(k-s.a+1,cols),f.delta)
   flow=-f.delta*f.prezzo-f.costo
   np.add.at(cash,k-s.a+1,flow)
   mincash=min(mincash,10000+flow.cumsum().min())
   q=q.cumsum(0);assert q.min()>=0 and mincash>=-1e-7
   ref=cash.cumsum()+(q*s.op[s.a:s.b+1,u]).sum(1)
   if s.div is not None:ref+=(q*s.div[s.a:s.b+1,u]).sum(1).cumsum()
   err=np.max(abs(nv-ref));assert err<1e-6
   maxerr=max(err,maxerr)
   b=f.delta.abs().groupby([f.k,f.j]).sum()
   t,z=map(np.asarray,zip(*b.index));vol=s.vol[t,z];qty=b.to_numpy()
   scenario=sc.replace('_V','');frac=s.scen[scenario][3]
   if name!='libere':assert (qty<=np.floor(frac*s.med[t,z])).all()
   if sc.endswith('_V') or sc=='consuntivo':assert (qty<=np.floor(frac*vol)).all()
   over=qty>vol;unknown=~np.isfinite(vol)
   assert over.sum()+unknown.sum()==r.oltre100
   for i in np.where(over|unknown)[0]:
    evt.append([m,name,sc,s.d[t[i]],s.tk[z[i]],qty[i],vol[i],int(unknown[i])])
   data=r._asdict();del data['Index']
   data.update(oltre100=over.sum(),ignoto=unknown.sum(),oltre10=(qty>vol*.1).sum(),giorni_titolo=len(qty))
   allcounts.append(data)
   if name in ['AR000','WF','WF_liq','SR000','AM000','Q_WF_liq','Q_AR000','Ridge']:
    for y in [2024,2025,2026]:
     a=date.searchsorted(str(y)+'-01-01');e=min(n-1,date.searchsorted(str(y+1)+'-01-01'))
     au.append([m,name,sc,y,nv[e]/nv[a]-1])
  checks.append([m,add or 'principale',len(h),len(mov),mincash,maxerr])
  if add:continue
  # Un medesimo campione di blocchi circolari per tutti i conti di ciascun mercato.
  rng=np.random.default_rng(20261227)
  series=np.array([v[name+'_'+sc] for name in ['AR000','WF','WF_liq'] for sc in ['base','stress1','stress2']])
  ret=series[:,1:]/series[:,:-1]-1
  L=n-1
  def calc(w):
   mu=w@ret.T/L
   sd=np.sqrt((w@(ret**2).T-L*mu**2)/(L-1))
   down=np.sqrt(w@(np.minimum(ret,0)**2).T/L)
   sh=mu*np.sqrt(252)/sd;so=mu*np.sqrt(252)/down
   cagr=np.expm1(w@np.log1p(ret).T/years)
   a=np.stack([sh,so,.5*(sh+so/1.5),cagr],axis=-1).reshape(len(w),3,3,4)
   return a[:,1:]-a[:,:1]
  point=calc(np.ones((1,L)))[0];boot=[]
  for _ in range(40):
   idx=(rng.integers(L,size=(250,(L+20)//21,1))+np.arange(21))%L
   wt=np.zeros((250,L));np.add.at(wt,(np.arange(250)[:,None],idx.reshape(250,-1)[:,:L]),1.)
   boot.append(calc(wt))
  boot=np.concatenate(boot)
  sd=boot.std(0,ddof=1)
  t=np.abs(boot-point)/np.where(sd>1e-10,sd,np.inf)
  crit=np.quantile(t.max(axis=(1,2,3)),1-.05/3)
  for i,name in enumerate(['WF','WF_liq']):
   for j,sc in enumerate(['base','stress1','stress2']):
    for k,met in enumerate(['Sharpe','Sortino','score','CAGR']):
     x=point[i,j,k];radius=crit*sd[i,j,k]
     rows.append([m,name,sc,met,x,x-radius,x+radius,crit])
for m in ['TR','USA','EU']:verify(m)
for file,rec,names in [('bande',rows,'area modello scenario metrica delta inf sup critico'),('anni',au,'area modello scenario anno rendimento'),('audit',checks,'area fase percorsi ordini cassa_minima errore_massimo'),('eventi',evt,'area modello scenario data strumento quantita volume mancante')]:
 pd.DataFrame(rec,columns=names.split()).to_csv(B/(file+'.csv'),index=False)
df=pd.DataFrame(allcounts)
df.to_csv(B/'risultati.csv',index=False)
# Effetti medi condizionati a tutti gli altri fattori, sui percorsi fissi.
fx=[]
for (m,sc),g in df[df.modello.isin(s.codes)].groupby(['area','scenario']):
 if sc not in s.scen:continue
 a=g.set_index('modello')
 for i,origin,opts in [(0,'A','LDS'),(1,'M','R'),(2,'0','1'),(3,'0','1'),(4,'0','1')]:
  for opt in opts:
   ix=[x for x in s.codes if x[i]==origin];jx=[x[:i]+opt+x[i+1:] for x in ix]
   for met in ['CAGR','Sharpe','Sortino','DD']:
    z=a.loc[jx,met].to_numpy()-a.loc[ix,met].to_numpy()
    fx.append((m,sc,i,origin,opt,met,len(z),z.mean(),z.min(),z.max()))
pd.DataFrame(fx,columns='area scenario posizione da a metrica confronti media minimo massimo'.split()).to_csv(B/'effetti.csv',index=False)
print(pd.read_csv(B/'audit.csv'))
