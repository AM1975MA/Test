from pathlib import Path
import numpy as np,pandas as pd,json,sys
B=Path('W18');P=B/'privato'
v=pd.read_csv(B/'mesi.csv');stat=pd.read_csv(B/'conti.csv');a=pd.read_csv(P/'anagrafica.csv')
orig=pd.read_csv('W17/privato/universo.csv',keep_default_na=False)
anal=[];sensitivity=[];dist=[];quality=[];inc=[];roll=[];freq=[];nd=[]
r=np.random.default_rng(16027)
block=((r.integers(34,size=(10000,6,1))+np.arange(6))%34).reshape(10000,-1)[:,:34]
for m in ['TR','USA','EU']:
 t=v.query('area==@m').pivot(index='mese',columns='strategia',values='logret')
 c=stat.query("area==@m and scenario=='base'").set_index('strategia')
 ref=np.load('rebuild/senza/grid_'+m+'d2.npz')
 d=pd.DatetimeIndex(ref['dates']);mo=np.flatnonzero(~d.to_period('M').duplicated())[48:];yr=(d[mo[-1]]-d[mo[0]]).days/365.2425
 assert len(t)==34 and not t.isna().any().any()
 for k in t:
  x=t[k].to_numpy()
  np.testing.assert_allclose(1e4*np.exp(x.sum()),c.loc[k,'capitale'],atol=1.e-6,rtol=0)
  for n in (1,3):
   remove=np.argsort(-x)[:n];xx=np.delete(x,remove)
   sensitivity.append([m,k,n,' '.join(t.index[remove]),100*np.expm1(xx.sum()*12/len(xx)),100*np.expm1(xx.sum()/yr)])
 tests=[('G','M'),('Nuovi','M6'),('Nuovi','Ridge'),('Locale','M6locale'),('Locale','Ridge'),('Esterno','Locale'),('Selettiva','G'),('Stretta','G'),('Libero','Locale')]
 if m=='USA':tests+=[('Ponte','Semestre')]
 for k,l in tests:
  x,y=t[k].to_numpy(),t[l].to_numpy()
  delta=100*(np.exp(x.sum()/yr)-np.exp(y.sum()/yr))
  boot=100*(np.exp(x[block].sum(1)/yr)-np.exp(y[block].sum(1)/yr))
  d12=np.expm1(np.convolve(x,np.ones(12),'valid'))-np.expm1(np.convolve(y,np.ones(12),'valid'))
  top=np.argsort(y-x)
  def leave(n):
   z=top[n:];return 100*(np.exp(x[z].mean()*12)-np.exp(y[z].mean()*12))
  anal.append([m,k,l,delta,*np.percentile(boot,[2.5,97.5]),(x>y+1.e-12).sum(),np.sum(abs(x-y)<=1e-12),np.sum(d12>1e-12),np.median(d12)*100,leave(1),leave(3),' '.join(t.index[top[:3]])])
  dist.append(boot)
  for i,q in enumerate(d12):roll.append([m,k,l,t.index[i],t.index[i+11],100*q])
 z=np.load(P/(m+'_mercato.npz'));nday=pd.DatetimeIndex(z['dates']);dt=nday.get_indexer(d[mo[:-1]]);cl=z['daily'][:,:,1]
 avail=np.array([np.isfinite(cl[j-1])&(np.isfinite(cl[j-63:j]).sum(0)>=57) for j in dt])
 new=a[a.ammesso&(a.area==m)].set_index('ticker').loc[z['names']]
 for j,row in enumerate(avail):nd.append([m,t.index[j],row.sum()])
 for b in (['Nuovi','Ponte'] if m=='USA' else ['Nuovi']):
  g=pd.read_csv(P/f'{m}_{b}.csv');h=g[np.isfinite(g['corr'])]
  assert (g.ultima<g.data).all()
  quality.append([m,b,len(g),len(h),h['corr'].median(),h.errore.median(),h.base.sum(),h.stretta.sum(),h.nuovo.nunique(),int(avail.any(0).sum()),avail.sum(1).min(),avail.sum(1).max()])
 se=pd.read_csv(P/f'{m}_selezione.csv')
 for (met,k),f in se.groupby(['metodo','strategia']):freq.append([m,met,k,len(f)])
 if m=='TR':
  new['indice']=new.famiglia.str.split(' | ',regex=False).str[0].str.lower().str.strip()
  new['giavisto']=new.indice.isin(orig.indice)
  new['eleggibile']=avail.any(0)
  de=pd.read_csv(P/'contributi.csv').query("area=='TR' and nuovo")
  for k in ['Nuovi','Locale','Ridge','Selettiva','Stretta','M6','M6locale','Esterno']:
   tickers=de[de.strategia==k].titolo
   q=new.loc[tickers]
   inc.append([k,len(new),new.giavisto.sum(),new.eleggibile.sum(),len(q),q.giavisto.sum(),q.loc[~q.giavisto,'indice'].nunique(),de[(de.strategia==k)&de.titolo.isin(q.index[~q.giavisto])].peso.sum()])
  new.to_csv(P/'famiglie_TR.csv')
def save(rows,cols,path):
 df=pd.DataFrame(rows,columns=cols.split());df.to_csv(B/(path+'.csv'),index=False,float_format='%.10g');return df
f=pd.DataFrame(anal,columns='area A B delta p025 p975 vinti pari finestre12_vinte mediana12 senza1 senza3 esclusi'.split())
M=np.stack(dist,axis=1);x=f.delta.to_numpy()
sd=M.std(0,ddof=1);ok=sd>1e-9
q=np.percentile(np.max(np.abs((M[:,ok]-x[ok])/sd[ok]),axis=1),95)
f['inf_sim']=x-sd*q;f['sup_sim']=x+sd*q
f.to_csv(B/'confronti.csv',index=False,float_format='%.10g')
save(quality,'area serie casi assegnati corr_mediana errore_mediano accettati stretti unici selezionabili_una_volta min_mese max_mese','replica')
save(inc,'strategia pannello indice_gia_noto eleggibili_una_volta comprati comprati_indice_noto nuovi_indici peso_nuovi_indici','famiglie')
save(sensitivity,'area serie n rimossi CAGR_rimanenti CAGR_azzerati','concentrazione')
save(roll,'area A B inizio fine vantaggio_pp','finestre')
save(freq,'area metodo modello mesi','frequenze')
save(nd,'area mese disponibili','ammessi')
print(f[['area','A','B','delta','p025','p975','vinti','senza3']].round(2).to_string(index=False))
