"""Calcola le statistiche dai risultati privati. Esplorazione storica."""
from pathlib import Path
import numpy as np,pandas as pd
w=Path('W22');p=w/'privato'
def read(fn):
 z=pd.read_csv(p/(fn+'.csv'),float_precision='round_trip')
 z['campo']=np.where(z.gruppo=='FULL','catalogo','panieri')
 return z
def save(rows,fn,cols=None):
 a=pd.DataFrame(rows,columns=cols.split()) if cols else rows
 a.to_csv(w/(fn+'.csv'),index=False,float_format='%.10g')
 return a
df=read('conti');x=read('scelte');ev=read('stop');rr=read('rami')
assert __debug__ and len(df)==93*3*15 and len(x)==93*34*9
assert not df.duplicated(['area','gruppo','scenario','metodo']).any()
print('Conti',len(df),'errore massimo NAV',df.erroreNAV.max(),'cassa minima',df.cassaMin.min())
print('Decisioni su D',sum(x.stato=='D'),'su T',sum(x.stato=='T'),'alternative incluse conferme',len(rr))
eps=1e-8
x['cambio']=(x.precedente>=0)&(x.precedente!=x.scelta)
x['conferma']=x.precedente==x.scelta
x['attivo']=x.scelta>0
assert (x.attivo==(x.vantaggio>.02)).all()
def info(v):
 a=v[v.attivo];u=v.delta_pb
 return [len(v),len(a),v.cambio.sum(),v.azione.sum(),sum(u>eps),sum(abs(u)<=eps),sum(u<-eps),u.mean(),u.median(),v.costo_pb.mean(),v.lordo_pb.mean(),v.deltaDD.mean(),v.stop.sum(),v.vs_media_pb.mean(),sum(a.G!=a.scelta),sum(a.A!=a.scelta),sum(a.recente<=0),a.remoto.mean(),a.recente.mean(),a.rischio.mean(),a.vantaggio.mean()]
names='n diverse_D cambi ordini_diversi meglio pari peggio media_pb mediana_pb attriti_pb lordo_pb deltaDD stop vs_media_pb discorda_G_attive discorda_A_attive recente_nonpositivo_attive remoto_attive recente_attive rischio_attive margine_attive'
local=[];detail=[];months=[];sens=[];opts=[]
for k,v in x.groupby(['area','campo','stato','layer']):
 local.append([*k,*info(v)])
 if k[-1] not in ['L12','L13']:continue
 m=v.groupby('mese').delta_pb.mean()
 assert len(m)==34
 for date,b in v.groupby('mese'):
  months.append([*k,date,*info(b)])
 sens.append([*k,m.mean(),m.idxmin(),m.min(),m.drop(m.idxmin()).mean(),m.idxmax(),m.max(),m.drop(m.idxmax()).mean(),m.iloc[:24].mean(),m.drop(m.index[10]).mean(),m[m.index.str.startswith('2024')].mean(),m[m.index.str.startswith('2025')].mean(),m[m.index.str.startswith('2026')].mean()])
 for flt,flag in {'cambio':v.cambio,'conferma':v.conferma,'prima':v.precedente<0,'attive':v.attivo,'conferma_attiva':v.conferma&v.attivo,
  'cambio_attivo':v.cambio&v.attivo,'accordo_G_attive':v.attivo&(v.G==v.scelta),'disaccordo_G_attive':v.attivo&(v.G!=v.scelta),
  'accordo_A_attive':v.attivo&(v.A==v.scelta),'disaccordo_A_attive':v.attivo&(v.A!=v.scelta),
  'recente_nonpositivo_attive':v.attivo&(v.recente<=0),'recente_positivo_attive':v.attivo&(v.recente>0),
  **{'opzione'+str(i):v.scelta==i for i in range(4)}}.items():
  z=v[flag]
  if len(z):detail.append([*k,flt,*info(z)])
for k,z in rr[rr.layer.isin(['L12','L13'])].groupby(['area','campo','stato','layer']):
 a=z.pivot(index=['gruppo','mese'],columns='opzione',values='rendimento_pb')
 b=z.pivot(index=['gruppo','mese'],columns='opzione',values='scelta')
 assert a.shape[1]==4 and not a.isna().any().any()
 for i in range(4):
  u=a[i]-a[0];sel=b[0]==i
  opts.append([*k,i,len(a),sel.sum(),u.mean(),u[sel].mean(),u[~sel].mean(),sum(u>eps),sum(u<-eps)])
prefix='area campo stato layer '
save(local,'locale',prefix+names)
save(detail,'dettagli',prefix+'filtro '+names)
save(months,'mesi',prefix+'mese '+names)
save(sens,'sensibilita',prefix+'media_pb peggiore valore_min senza_min migliore valore_max senza_max senza2026 senza_nov24 anno24 anno25 anno26')
save(opts,'alternative',prefix+'opzione n scelte media_pb quando_scelta_pb quando_scartata_pb meglio peggio')
stats=[]
for key,v in ev.groupby(['area','campo','stato','tipo']):
 a=v.r5.dropna()
 b=v.drop_duplicates(['giorno','id']).r5.dropna()
 stats.append([*key,len(v),len(a),a.mean(),a.median(),sum(a>0),len(v.drop_duplicates(['giorno','id'])),len(b),b.mean(),b.median(),sum(b>0)])
save(stats,'uscite','area campo stato tipo stop validi media5 mediana5 positivi distinti distinti_validi media5_distinti mediana5_distinti positivi_distinti')
pairs=[(a,b) for a in ('F','G','A','M1213') for b in ('T','D')]
extras=[('T','D'),('L1213','D'),('T','M1213'),('T','M12'),('T','M13'),('L12','D'),('L13','D'),('D','R'),('D','R010'),('D101','D'),('XD101','D'),('XD101','R')]
sums=[];contr=[];inter=[]
for (area,sc,campo),part in df.groupby(['area','scenario','campo']):
 d={k:v.set_index('gruppo').sort_index() for k,v in part.groupby('metodo')}
 for k,v in d.items():
  sums.append([area,campo,sc,k,len(v),v.CAGR.median(),v.CAGR.quantile(.1),v.maxDD.median(),v.Sharpe.median(),v.vol.median(),v.ordini.median(),v.stop.median(),v.commissioni.median(),v.attriti.median(),v.saldo.median()])
 for a,b in pairs+extras:
  c=d[a].select_dtypes('number')-d[b].select_dtypes('number')
  r=c.CAGR
  contr.append([area,campo,sc,a,b,len(c),r.median(),r.quantile(.1),sum(r>eps),sum(abs(r)<=eps),sum(r<-eps),c.maxDD.median(),sum(c.maxDD>eps),sum((c.maxDD>eps)&(r>eps)),c.Sharpe.median(),c.ordini.median(),c.stop.median(),c.attriti.median(),c.saldo.median()])
 for ctx,t,l,r,base in [('D','L1213','L12','L13','D'),('T','T','M13','M12','M1213')]:
  for met in ['CAGR','maxDD']:
   aa,bb,cc,dd=[d[j][met] for j in (t,l,r,base)]
   v=aa-bb-cc+dd
   inter.append([area,campo,sc,ctx,met,len(v),(bb-dd).median(),(cc-dd).median(),(aa-dd).median(),v.median(),v.mean(),sum(v>eps),sum(v<-eps)])
save(sums,'conti','area campo scenario metodo n CAGR p10 maxDD Sharpe vol ordini stop commissioni attriti saldo')
res=save(contr,'confronti','area campo scenario variante controllo n deltaCAGR p10 meglio pari peggio deltaDD difende entrambi deltaSharpe ordini stop attriti saldo')
save(inter,'incroci','area campo scenario contesto metrica n solo12 solo13 entrambi interazione_mediana interazione_media positiva negativa')
rng=np.random.default_rng(20261228)
idx=((rng.integers(0,34,(10000,6,1))+np.arange(6))%34).reshape(-1,36)[:,:34]
C=np.stack([np.bincount(v,minlength=34) for v in idx])
reps=[];cells=[];periods=[];tot=np.zeros(3,int)
methods=sorted(df.metodo.unique())
for area in ['TR','USA','EU']:
 arr=[]
 groups=['FULL']+sorted(set(df.gruppo)-{'FULL'})
 for g in groups:
  with np.load(p/(g+'_'+area+'.npz')) as file:
   mo=file['month'];m=pd.DatetimeIndex(file['dates'][mo])
   assert str(m[10])[:7]=='2024-11'
   arr.append(np.stack([np.diff(np.log(file[n][mo])) for n in methods]))
   tot+=[int(file[k]) for k in ['parita','prefissi','replay']]
 arr=np.stack(arr,axis=1)
 assert arr.shape==(15,31,34)
 dur=np.diff(m.values).astype('timedelta64[D]').astype(float)
 def annual(a,days):return np.expm1(a.sum(-1)*(365.2425/days.sum()))*100
 ori=annual(arr,dur)
 boot=np.expm1((arr@C.T)/(dur.sum()/365.2425))*100
 for a,b in pairs+extras:
  i=methods.index(a);j=methods.index(b)
  for kind,subset in [('panieri',slice(1,None)),('catalogo',slice(0,1))]:
   theta=np.median((ori[i]-ori[j])[subset])
   base=res.query("area==@area and campo==@kind and scenario=='base' and variante==@a and controllo==@b").iloc[0].deltaCAGR
   assert abs(theta-base)<1.e-9
   if (a,b) in pairs:
    reps.append(np.median((boot[i]-boot[j])[subset],axis=0));cells.append([area,kind,a,b,theta])
   def omit(keep):
    sc=annual(arr[[i,j],subset,:][:,:,keep],dur[keep])
    return np.median(sc[0]-sc[1])
   ex=[omit(np.arange(34)!=k) for k in range(34)]
   periods.append([area,kind,a,b,theta,omit(np.arange(34)<24),min(ex),str(m[np.argmin(ex)].date())[:7],max(ex),str(m[np.argmax(ex)].date())[:7],sum(np.array(ex)>eps),ex[10]])
assert len(cells)==48
arr=np.array(reps);theta=np.array([v[-1] for v in cells]);se=arr.std(axis=1,ddof=1)
assert (se>1.e-10).all()
q=np.quantile((abs(arr-theta[:,None])/se[:,None]).max(0),.95)
for r,s in zip(cells,se):
 a=r[-1];r.extend([s,a-q*s,a+q*s,q])
ci=save(cells,'intervalli','area campo variante controllo delta dev inf sup soglia')
save(periods,'periodi','area campo variante controllo delta senza2026 minimo mese_tolto_min massimo mese_tolto_max omissioni_positive senza_nov24')
print('Parità esatte W21 (NAV e ordini), prefissi e rami ricostruiti',*tot)
print('Contrasti',len(cells),'quantile',q,'escludono lo zero',sum((ci.inf>0)|(ci.sup<0)))
