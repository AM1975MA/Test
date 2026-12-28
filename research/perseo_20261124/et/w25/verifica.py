"""Verifiche indipendenti su risultati W25 e W25B e calendario. Eseguibile dal solo archivio W25."""
import pandas as pd,numpy as np
from pathlib import Path
p=Path('W25/privato');r=Path('W25/riepiloghi')
df=pd.read_csv(p/'universo.csv',keep_default_na=False)
tr=df[df.market=='TR'].reset_index(drop=True)
k=tr.indice.str.contains('^(?:msci|ftse) korea ');o=tr.indice.str.contains('gold miners|commodity producers gold')
tr['tema']=np.select([k,o],['Corea','Auriferi'],'Altre')
assert k.sum()==4 and o.sum()==7
rows=[]
for lab,ex in [('base',False*k),('K',k),('O',o),('KO',k|o)]:
 q=p if lab=='base' else p/lab
 t=pd.read_csv(q/'tagli.csv');fit=pd.read_csv(q/'fit.csv');a=pd.read_csv(q/'audit.csv')
 assert len(t)==3162 and t.distanza.min()>=18 and (t.mese>t.taglio).all() and (t.margine_ridge>=5).all()
 assert len(fit)==1829 and fit.ripiego.sum()==0 and (fit.maturazione<fit.mese).all() and (fit.ammissione<fit.mese).all()
 assert a.errore.max()<1e-6 and a.cassa.min()>-1e-6
 sums=[]
 for f in sorted(q.glob('conti_*.npz')):
  _,g,m=f.stem.split('_')
  with np.load(f) as z:
   d=pd.DatetimeIndex(z['dates']);start=int(z['start']);end=len(d)-1;mo=z['mo']
   assert np.array_equal(z['D_ids'],z['XB_ids']) and np.array_equal(z['D_w']>0,z['XB_w']>0)
   assert all((d[start+mo].to_period('M')==pd.period_range('2024-01','2026-11',freq='M')))
   for model in ('D','XB','R'):
    if m=='TR':assert not np.isin(z[model+'_ids'],np.flatnonzero(ex)).any()
    for sc in ('base','ritardo'):
     x=z[model+'_'+sc];o1=z[model+'_'+sc+'_ord'];j=o1['id'].astype(int)
     if m=='TR':assert not ex.to_numpy()[j].any()
     if g!='FULL':assert df.loc[df.market==m,g].values[j].all()
     assert np.isclose(x[0],10000) and (o1['day']<end).all()
     sums.append([g,m,sc,model,100*((x[-1]/x[0])**(365.2425/(d[end]-d[start]).days)-1),100*(x[-1]/x[mo[24]]-1)])
 f=pd.DataFrame(sums,columns=['g','area','sc','k','CAGR','nel26'])
 assert len(f)==558
 ref=pd.read_csv(r/'ricalcoli.csv');ref=ref[ref.esclusi==('nessuna' if lab=='base' else lab)]
 for (m,sc),z in f.groupby(['area','sc']):
  for scope,zz in [('panieri',z[z.g!='FULL']),('intero',z[z.g=='FULL'])]:
   c=ref[(ref.insieme==scope)&(ref.area==m)&(ref.sc==sc)].set_index('k')
   for col,dc in [('CAGR','delta'),('nel26','d26')]:
    nav=zz.pivot(index='g',columns='k',values=col)
    assert len(nav)==(30 if scope=='panieri' else 1)
    np.testing.assert_allclose(nav.subtract(nav.R,axis=0).median(),c.loc[nav.columns,dc],atol=1.e-7)
 rows.append([lab,len(t),t.distanza.min(),t.margine_ridge.min(),len(fit),fit.ripiego.sum(),len(a),a.errore.max(),len(f)])
pd.DataFrame(rows,columns='caso mesi distanza_min ridge_min stime ripieghi conti errore_max controlli'.split()).to_csv(r/'verifica.csv',index=False)
t=pd.read_csv(p/'contributi.csv.gz');t=t[t.area=='TR'].merge(tr[['ticker','tema','symbol']],on='ticker',validate='m:1');t['insieme']=np.where(t.g=='FULL','intero','panieri')
h=t.groupby(['insieme','sc','mese','tema','k']).netto.sum().unstack().fillna(0)
h=h.div(np.where(h.index.get_level_values(0)=='panieri',30,1),axis=0)
for i in ('D','XB'):h[i+'_R']=h[i]-h.R
h.to_csv(r/'temi_mese.csv',float_format='%.10g')
print(h.loc['panieri','base'].loc[['2026-04','2026-05']].round(2))
s=pd.read_csv(p/'scelte.csv.gz').query("area=='TR' and lag==0 and g!='FULL' and mese>='2026'").merge(tr[['ticker','tema','symbol']],on='ticker',validate='m:1')
u=s.groupby(['mese','k','tema']).agg(n=('g','size'),con_tema=('g','nunique'),valide=('valutabile','sum'),rendimento=('rendimento','mean')).reset_index()
u.to_csv(r/'frequenza.csv',index=False,float_format='%.9g')
print(u.query("mese in ('2026-04','2026-05') and k!='N'").round(2))
a=pd.read_csv(p/'ordiniTR.csv.gz').query("sc=='base'").merge(tr[['isin','tema','symbol']],on='isin',validate='m:1')
a['anomalo']=(~a.valida)|(a.quota.abs()>a.volume)
print(a.groupby(['tema','k']).agg(ordini=('g','size'),anomali=('anomalo','sum')))
print(a.query("g=='FULL' and anomalo")[['k','data','symbol','volume','lato','quota']])
print(rows)
a['periodo']=a.data.str[:4]
a['quota_volume']=a.quota.abs()/a.volume.where(a.volume>0)
a['oltre_stress']=a.quota.abs()>.01*a.med20
a.groupby(['periodo','tema','k']).agg(ordini=('g','size'),eccezioni=('anomalo','sum'),mediana=('quota_volume','median'),massimo=('quota_volume','max'),oltre1_preventivo=('oltre_stress','sum')).to_csv(r/'liquidita_temi.csv',float_format='%.10g')
x=t[t.g!='FULL'].groupby(['sc','mese','symbol','k']).netto.sum().unstack().fillna(0)/30
for i in ('D','XB'):x[i+'_R']=x[i]-x.R
x.to_csv(p/'contributi_mese_TR.csv',float_format='%.10g')
