"""Confronti W20 e supplemento W20B. Tutte le differenze sono appaiate."""
import numpy as np,pandas as pd
from pathlib import Path
w=Path('W20');p=w/'privato'
areas=['TR','USA','EU'];gs=['FULL']+[f'{i:02}{j}' for i in range(1,16) for j in 'AB']
def read(s):return pd.read_csv(p/(s+'.csv'))
def write(a,s,cols=None):
 if cols:a=pd.DataFrame(a,columns=cols.split())
 a.to_csv(w/(s+'.csv'),index=False,float_format='%.10g')
 return a
df=pd.concat([read('conti'),read('supplemento')],ignore_index=True)
assert df.erroreNAV.max()<1e-6 and df.cassaMin.min()>-1e-6
assert not df.duplicated(['area','gruppo','scenario','metodo']).any()
print('conti',len(df),'righe base',sum(df.scenario=='base'),'errore',df.erroreNAV.max(),'cassa minima',df.cassaMin.min())
write(df.query("gruppo in ['FULL','T123'] and scenario=='base'"),'cataloghi')
res=[]
for (area,sc),z in df.query("gruppo!='T123'").groupby(['area','scenario']):
 a=z[z.gruppo!='FULL'];ref=a[a.metodo=='R'].set_index('gruppo');cat=z[z.gruppo=='FULL'].set_index('metodo')
 for name,v in a.groupby('metodo'):
  b=v.set_index('gruppo').loc[ref.index];c=cat.loc[name];assert len(b)==30
  diff=b.CAGR-ref.CAGR;draw=b.maxDD-ref.maxDD
  res.append([area,sc,name,c.CAGR,c.maxDD,b.CAGR.median(),b.CAGR.quantile(.1),b.CAGR.min(),sum(b.CAGR<0),b.maxDD.median(),b.maxDD.min(),diff.median(),draw.median(),sum(diff>1e-8),sum(draw>1e-8),sum((diff>1e-8)&(draw>1e-8)),b.Sharpe.median(),b.ordini.median(),b.costi.median(),b.stop.median(),b.anno24.median(),b.anno25.median(),b.anno26.median()])
summary=write(res,'risultati','area scenario metodo catalogo maxDD_catalogo mediana p10 minimo perdite maxDD_mediano maxDD_peggiore delta_R delta_DD_R batte_R difende_R entrambi Sharpe ordini costi stop anno24 anno25 anno26')
# Statistiche sui cambi, con e senza selezione retrospettiva di T123
x=read('cambi');x['ambito']=x.gruppo.where(x.gruppo.isin(['T123','FULL']),'panieri')
write(x.query("gruppo=='T123' and cambio==1"),'T123')
diag=[]
for (area,grp),q in x.groupby(['area','ambito']):
 for label,v in [('tutti',q),('cambio',q[q.cambio==1]),('resta',q[q.cambio==0]),('margine_basso',q[(q.cambio==1)&(q.margine<=q[q.cambio==1].margine.median())]),('margine_alto',q[(q.cambio==1)&(q.margine>q[q.cambio==1].margine.median())])]:
  f=v.effetto.dropna()
  if not len(v):continue
  # Scarto additivo logaritmico contro R. Somma prima per conto, poi media sui conti inclusi, anche senza eventi.
  excess=100*(np.log1p(v.conto/100)-np.log1p(v.Ridge/100))
  diag.append([area,grp,label,len(v),v.rho.mean(),v.rhoCap.mean(),v.rho6.mean(),v.rango.mean(),sum(v.rango<7),sum(v.rango==7),sum(v.rango>7),v.penalita.sum(),len(f),sum(f>1e-8),sum(f<-1.e-8),f.mean(),f.median(),v.margine.median(),v.diffCap.mean(),v.diff6.mean(),excess.sum()/q.gruppo.nunique(),v.conto.min()])
write(diag,'diagnosi','area ambito fase mesi rho rhoCap rho6 rango sopra pari sotto diverso_da_capitale cambi favorevoli sfavorevoli effetto_medio effetto_mediano margine_mediano vantaggio_log vantaggio_log6 scarto_log_R peggior_mese')
a=read('coppie')
a['ambito']=a.gruppo.where(a.gruppo.isin(['T123','FULL']),'panieri')
a=a.merge(a.query("metodo=='R'")[['area','gruppo','data','lordo']].rename(columns={'lordo':'ref'}),on=['area','gruppo','data'],validate='m:1');a['scarto']=a.lordo-a.ref
write(a.groupby(['area','ambito','metodo']).agg(mesi=('data','size'),validi=('scarto','count'),diversi=('cambia','sum'),nomi=('nomi','mean'),coppie=('coppie','mean'),sostituzioni=('sostituzione','sum'),stessaFamiglia=('stessaFamiglia','sum'),voto_fuori=('fuori','mean'),vantaggio_lordo=('scarto','mean')).reset_index(),'formazione')
st=read('stati');st['ambito']=st.gruppo.where(st.gruppo.isin(['T123','FULL']),'panieri')
write(st.drop(columns='gruppo').groupby(['area','ambito','metodo']).median().reset_index(),'esposizione')
ab=[]
for name,par in [('finestre','prudenza'),('parametri','budget')]:
 t=read(name);t['ambito']=t.gruppo.where(t.gruppo.isin(['T123','FULL']),'panieri')
 for (ar,am),f in t.groupby(['area','ambito']):
  assert (f.taglio<f.mese).all()
  for k in ('concentrazione',par):ab.append([ar,am,name,k,len(f),f[k].min(),f[k].median(),f[k].max()])
write(ab,'tarature','area ambito prova parametro casi minimo mediana massimo')
# 60 intervalli congiunti nella famiglia principale e 36 separati nel supplemento.
comparisons={'W20':[(a,'R') for a in ['G','C','F','D','L','A']]+[('F','C'),('D','C'),('A','L'),('A','P11')],
 'W20B':[('DCOM','RCOM'),('D','NOVE'),('D','STORICO'),('B','D'),('B','Q11'),('B','R')]}
names=sorted({n for arr in comparisons.values() for pair in arr for n in pair}|{'RINVIO','VD','V13','V2','R_DIFESE','L_DIFESE','D011','D101','D110','D001','D000','R000','R001','R010','R011','R111','D100','D010','D111','R110','R100','R101'})
rng=np.random.default_rng(20261227)
idx=(rng.integers(0,34,(10000,6,1))+np.arange(6))%34;idx=idx.reshape(-1,36)[:,:34]
counts=np.stack([np.bincount(i,minlength=34) for i in idx])
ci={k:[] for k in comparisons};traces=[];influence=[];effects=[];pref=0;summary2=[]
for area in areas:
 block=[]
 for g in gs:
  with np.load(p/(g+'_'+area+'.npz')) as src,np.load(p/('B_'+g+'_'+area+'.npz')) as b:
   pref+=int(src['n_prefix']+b['n_prefix'])
   mo=src['month'];ds=pd.DatetimeIndex(src['dates'])[mo];yr=(ds[-1]-ds[0]).days/365.2425
   seq=np.stack([(src if k in src else b)[k][mo] for k in names])
   block.append(np.diff(np.log(seq),axis=1))
   for k,v in zip(names,seq):
    for j,value in enumerate(v):traces.append((area,g,k,str(ds[j].date()),value))
 arr=np.stack(block)
 tab=df.query("area==@area and scenario=='base' and gruppo!='T123'").pivot(index='gruppo',columns='metodo',values='CAGR').loc[gs,names].to_numpy()
 np.testing.assert_allclose(100*np.expm1(arr.sum(-1)/yr),tab,atol=1.e-8,rtol=0)
 # Sincronizzare intere traiettorie temporali tra le aree e i panieri (nessun nuovo fit).
 sims=100*np.expm1((counts@arr.reshape(-1,34).T/yr).reshape(-1,len(gs),len(names)))
 for family,pairs in comparisons.items():
  for f,t in pairs:
   i=names.index(f);j=names.index(t)
   diff=tab[:,i]-tab[:,j];sd=sims[:,:,i]-sims[:,:,j]
   for label,obs,sample,rounds in [('catalogo',diff[0],sd[:,0],diff[:1]),('panieri',np.median(diff[1:]),np.median(sd[:,1:],axis=1),diff[1:])]:
    ci[family].append((area,label,f,t,obs,(rounds>1.e-8).sum(),len(rounds),sample))
 for f,t in [('G','R'),('D','R'),('D','C'),('B','R'),('B','D'),('D','STORICO')]:
  i,j=names.index(f),names.index(t)
  for lbl,ss in [('catalogo',slice(0,1)),('panieri',slice(1,None))]:
   for yy in [0,2024,2025,2026]:
    ok=ds[:-1].year!=yy;tt=yr if yy==0 else yr*ok.mean()
    cagr=100*np.expm1(arr[ss][:,[i,j]][:,:,ok].sum(-1)/tt);q=cagr[:,0]-cagr[:,1]
    influence.append([area,lbl,f,t,yy,ok.sum(),np.median(q),sum(q>1e-8)])
 # Da R a D, un passo per volta. Variazioni nell'ordine indicato, con confronto fattoriale separato.
 pairs=[('R000','R'),('DCOM','RCOM'),('D000','DCOM'),('D010','D000'),('D110','D010'),('D111','D110'),('D','D011'),('D','D101'),('R111','R'),('D','D001')]
 for k,l in pairs:
  delta=tab[:,names.index(k)]-tab[:,names.index(l)]
  effects.append([area,k,l,delta[0],np.median(delta[1:]),np.mean(delta[1:]),sum(delta[1:]>1e-8)])
 for label in ('R','D'):
  for h,axis in enumerate(['peso','esposizione','stop']):
   choose=[k for k in names if k.startswith(label) and len(k)==4 and k[1:].isdigit() and k[h+1]=='0']
   assert len(choose)==4
   z=np.array([tab[:,names.index(k[:h+1]+'1'+k[h+2:])]-tab[:,names.index(k)] for k in choose]).mean(0)
   summary2.append([area,label,axis,z[0],np.median(z[1:]),z[1:].mean(),(z[1:]>1e-8).sum()])
print('prefissi base + supplemento, escluso T123',pref)
write(effects,'passaggi','area finale iniziale diff_catalogo mediana media positivi')
write(summary2,'fattoriale','area fonte modifica diff_catalogo mediana media positivi')
write(influence,'anni','area ambito metodo riferimento anno_omesso mesi scarto positivi')
pd.DataFrame(traces,columns='area gruppo metodo data nav'.split()).to_csv(p/'mensili.csv',index=False,float_format='%.13g')
intervals=[]
for family,series in ci.items():
 obs=np.array([x[4] for x in series]);s=np.array([x[-1] for x in series]);sd=s.std(1,ddof=1)
 maxz=np.max(abs((s-obs[:,None])/np.maximum(1e-10,sd[:,None])),axis=0)
 k=np.quantile(maxz,.95);rad=k*sd
 for idx,z in enumerate(series):intervals.append([family,*z[:-1],obs[idx]-rad[idx],obs[idx]+rad[idx],k,*np.quantile(s[idx],[.025,.975])])
ci=write(intervals,'intervalli','prova area ambito metodo riferimento scarto vittorie casi basso alto multiplo p025 p975')
print('intervalli escludono zero',((ci.basso>0)|(ci.alto<0)).sum(),len(ci))
