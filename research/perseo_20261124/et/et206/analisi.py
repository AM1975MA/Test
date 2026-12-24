from simula import *
df=pd.concat([pd.read_csv(R/f'{s}.csv') for s in ['conti','wf']],ignore_index=True)
assert len(df)==8904 and df.errore.max()<2e-6 and not df.duplicated(['area','ramo','modello','paniere','scenario']).any()
cat=df.query("paniere==0").copy()
cat.to_csv(R/'cataloghi.csv',index=False)
ann=[];month=[];lr={};dates=pd.period_range('2020-01',periods=82,freq='M')
for r in cat.itertuples():
 a,t,b,s=r.area,r.ramo,r.modello,r.scenario
 z=np.load(V/f'{a}_{t}_{b}_{s}.npz');nav=z['nav'];day=pd.DatetimeIndex(z['date']);f=z['ordini'];ix=np.flatnonzero(~day.to_period('M').duplicated())
 assert len(nav)==len(day) and abs(nav[-1]-r.finale)<1e-6
 lr[a,t,b,s]=v=np.diff(np.log(nav[ix]))
 assert (day[ix[:-1]].to_period('M')==dates).all()
 month.extend([[a,t,b,s,d,day[ix[j]],day[ix[j+1]],np.expm1(v[j]),nav[ix[j+1]]] for j,d in enumerate(dates)])
 for l,h,y in [(i,min(i+12,82),str(i//12+2020)) for i in range(0,82,12)]+[(0,48,'2020-23'),(48,82,'2024-26'),(0,72,'2020-25'),(0,82,'totale')]:
  first,last=ix[l],ix[h];x=nav[first:last+1];sl=(f['day']>=first)&(f['day']<last)
  dd=1-x/np.maximum.accumulate(x)
  ann.append([a,t,b,s,y,day[first],day[last],x[0],x[-1],x[-1]/x[0]-1,(x[-1]/x[0])**(365.2425/(day[last]-day[first]).days)-1,dd.max(),day[first+dd.argmax()],sl.sum(),f['fee'][sl].sum()])
annual=pd.DataFrame(ann,columns='area ramo modello scenario periodo dal al iniziale finale rendimento cagr dd minimo ordini costi'.split())
annual.to_csv(R/'annuali.csv',index=False)
pd.DataFrame(month,columns='area ramo modello scenario mese dal al rendimento finale'.split()).to_csv(R/'mesi.csv',index=False)
# Bootstrap max-t centrato simultaneo su 19 alternative x 4 scenari x 4 conti.
rng=np.random.default_rng(20261224)
idx=((rng.integers(82,size=(5000,14,1))+np.arange(6))%82).reshape(5000,-1)[:,:82]
cnt=np.array([np.bincount(j,minlength=82) for j in idx])
yrs=(day[-1]-day[0]).days/365.2425
pairs=[];reps=[];omit=[];info=[]
areas=['P','TR','USA','EU']
for a in areas:
 for s in sc:
  base=lr[a,'C','UNICA',s]
  for b in list(grid)[1:]:
   x=lr[a,'C',b,s];g=x-base
   delta=np.exp(x.sum()/yrs)-np.exp(base.sum()/yrs)
   pairs.append([a,b,s,delta]);reps.append(np.exp(cnt@x/yrs)-np.exp(cnt@base/yrs))
   order=np.argsort(-g);one=np.expm1(g.sum()-g)
   omit.extend([[a,b,s,d,g[i],one[i]] for i,d in enumerate(dates)])
   info.append([a,b,s,np.expm1(g.sum()),one.min(),np.expm1(g.sum()-g[order[:3]].sum()),','.join(map(str,dates[order[:3]])),(one>1e-10).sum(),one[73]])
rep=np.array(reps);delta=np.array([p[-1] for p in pairs]);sd=rep.std(1,ddof=1)
assert sd.min()>0
cut=np.quantile(np.max(np.abs((rep-delta[:,None])/sd[:,None]),axis=0),.95)
bands=pd.DataFrame(pairs,columns='area modello scenario delta'.split());bands['inferiore']=delta-sd*cut;bands['superiore']=delta+sd*cut
bands.to_csv(R/'bande.csv',index=False)
pd.DataFrame(omit,columns='area modello scenario mese delta_log relativo_senza'.split()).to_csv(R/'omissioni.csv',index=False)
omit=pd.DataFrame(info,columns='area modello scenario relativo senza_migliore senza_tre mesi_eliminati n_positivi senza_feb26'.split())
omit.to_csv(R/'concentrazione.csv',index=False)
# Robustezza TR. Le differenze delle mediane e la mediana delle differenze non coincidono.
tab=[]
for (t,s),block in df.query('paniere!=0').groupby(['ramo','scenario']):
 a=block.pivot(index='paniere',columns='modello',values='cagr');d=block.pivot(index='paniere',columns='modello',values='dd')
 assert len(a)==90
 for b in models:
  v=a[b]-a.UNICA
  tab.append([t,b,s,a[b].median(),d[b].median(),v.median(),(v>1e-10).sum(),(v< -1e-10).sum(),(v.abs()<=1e-10).sum(),((v>1e-10)&(d[b]<=d.UNICA+.01)).sum()])
pan=pd.DataFrame(tab,columns='ramo modello scenario cagr_mediano dd_mediano delta_mediano vince perde pari vince_con_dd'.split())
pan.to_csv(R/'sottopanieri.csv',index=False)
c=cat.query("ramo=='C'").set_index(['area','modello','scenario']).sort_index()
def value(a,b,k='cagr',s='base'):return c.loc[(a,b,s),k]
screen=[]
for b in grid:
 adm=all(value(a,b,'dd')<=value(a,'UNICA','dd')+.01+1e-12 for a in areas) and value('P',b,s='congiunto')>=value('P','UNICA',s='congiunto')-1e-12
 wins=pan.query("ramo=='C' and scenario=='base' and modello==@b").vince.item()
 for a in areas:
  dc=value(a,b)-value(a,'UNICA');minc=min(value(a,b,s=s)-value(a,'UNICA',s=s) for s in sc)
  md=max(value(a,b,'dd',s)-value(a,'UNICA','dd',s) for s in sc)
  rem=omit.query("area==@a and modello==@b and scenario=='base'").senza_tre.item() if b!='UNICA' else 0
  passed=dc>=.01 and minc>=0 and md<=.01 and rem>0 and value(a,b)>=value(a,'F7') and (a!='P' or wins>45)
  screen.append([a,b,adm,value(a,b),value(a,b,'dd'),dc,minc,md,rem,wins if a=='P' else None,passed])
screen=pd.DataFrame(screen,columns='area modello ammesso cagr dd delta minimo_delta massimo_extra_dd senza_tre vince90 supera'.split()).sort_values(['area','cagr','dd'],ascending=[True,False,True])
screen.to_csv(R/'vaglio.csv',index=False)
print(screen.query("area=='P' or modello=='U-A'").round(5).to_string(index=False))
print(pan.query("modello in ['U-A','X','UNICA','E0013-AO']").round(5).to_string(index=False))
print(bands.query("modello=='U-A' and scenario=='base'").round(5))
print(annual.query("ramo=='C' and scenario=='base' and modello=='U-A' and area!='PV'").pivot(columns='area',index='periodo',values='rendimento').round(5))
print(cat.query("modello=='U-A' and scenario=='base'").round(5).to_string(index=False))
print(pd.read_csv(R/'replica.csv').groupby('origine').errore.agg(['max','size']))
