"""Riscontri pubblici, solo diagnostici. Nessun input di negoziazione o modello."""
from pathlib import Path
import numpy as np,pandas as pd
p=Path('W25/privato');r=Path('W25/riepiloghi')
df=pd.read_csv(p/'ordiniTR.csv.gz')
cat=pd.read_csv('W25/privato/universo.csv',keep_default_na=False).query("market=='TR'").set_index('isin')
assert cat.index.is_unique
pub=pd.read_csv(p/'riscontri_pdf.csv');quote=pd.read_csv(p/'rilevazioni.csv')
quote['istante']=pd.to_datetime(quote.giorno+' '+quote.ora,format='%d.%m.%Y %H:%M:%S')
quote=quote.sort_values('istante',kind='stable').drop_duplicates(['isin','istante','bid','ask','qbid','qask'])
assert (quote.ask>=quote.bid).all() and (quote[['qbid','qask','bid']]>0).all().all()
quote['pb']=20000*(quote.ask-quote.bid)/(quote.ask+quote.bid)
quote['fascia']=(quote.ora>='09:00:00')&(quote.ora<'17:30:00')
quote['dicembre']=quote.istante.dt.strftime('%Y-%m')=='2026-12'
quote['copre4750']=(quote.qbid*quote.bid>=4750)&(quote.qask*quote.ask>=4750)
quote.to_csv(p/'book.csv',index=False)
df['insieme']=np.where(df.g=='FULL','intero','panieri')
df['oltre_giorno']=(df.volume>0)&(df.quota.abs()>df.volume)
df['senza']=~(df.volume>0)
df['oltre1']=df.quota.abs()>df.med20*.01
df['anomalia']=~df.valida
df['esborso']=df.prezzo*df.quota.abs()
df['anno']=df.data.str[:4]
df['frazione']=df.quota.abs()/df.volume.where(df.volume>0)
df['multiplo']=df.quota.abs()/df.med20.where(df.med20>0)
b=df[df.sc=='base'].copy()
used=cat.loc[sorted(b['isin'].unique()),['symbol','motivo','pagina_tr','origine','listing','prima','ultima','indice']]
assert len(used)==290 and used.pagina_tr.ne('').all() and (b.data>=b['isin'].map(used.listing)).all()
used['trovato_testo']=used.index.isin(pub['isin']);used['pagina_pdf_374']=used.index.map(pub.set_index('isin').pagina)
assert used.index[~used.trovato_testo].to_list()==['IE00B5MJYC95']
used['n_foto']=quote.groupby('isin').size().reindex(used.index,fill_value=0)
used['ordini']=b.groupby('isin').size()
used['primo_ordine']=b.groupby('isin').data.min()
used['ultimo_ordine']=b.groupby('isin').data.max()
used.to_csv(p/'catalogo.csv')
print('rilevazioni',len(quote),quote['isin'].nunique(),'testo',used.trovato_testo.sum(),'catalogo non risolto',used[~used.trovato_testo].index.to_list())
print('data e ISIN in comune',len(quote.assign(data=quote.istante.dt.strftime('%Y-%m-%d')).merge(b,on=['data','isin'])))
rows=[];details=[];covers=[]
for lab,flt in [('tutte',quote.pb.notna()),('dicembre',quote.dicembre),('diurne',quote.fascia),('dicembre_diurne',quote.fascia&quote.dicembre)]:
 q=quote.loc[flt].drop_duplicates('isin',keep='last')
 covers.append([lab,len(q),q.copre4750.sum(),((q.qbid*q.bid>=9500)&(q.qask*q.ask>=9500)).sum(),q.pb.median(),q.pb.quantile(.9),sum(q.pb>30)])
 a=b.merge(q,on='isin',how='left',validate='m:1');a['esposta']=np.where(a.quota>0,a.qask,a.qbid)
 a['insuff']=a.esposta<a.quota.abs();a['costo_lato_pb']=a.pb/2
 if lab=='tutte':a.to_csv(p/'incrocio_book.csv.gz',index=False,compression={'method':'gzip','mtime':0})
 for (scope,k),z in a.groupby(['insieme','k']):
  for periodo,sub in [('tutto',z),('2026',z[z.anno=='2026'])]:
   ok=sub[sub.pb.notna()]
   rows.append([lab,scope,k,periodo,len(sub),len(ok),ok['isin'].nunique(),ok.insuff.sum(),ok.pb.median(),(ok.pb>30).sum(),ok.query("lato=='stop'").insuff.sum()])
pd.DataFrame(covers,columns='campione isin copre4750 copre9500 pb_med pb_p90 oltre30'.split()).to_csv(r/'taglie.csv',index=False)
pd.DataFrame(rows,columns='campione insieme k periodo ordini osservabili isin insufficienti spread_pb_med oltre30 stop_insufficienti'.split()).to_csv(r/'book.csv',index=False)
for lab,sub in [('tutto',df),('2026',df[df.anno=='2026'])]:
 for (scope,sc,k),z in sub.groupby(['insieme','sc','k']):
  for side,v in [('tutti',z),*list(z.groupby('lato'))]:
   details.append([scope,sc,k,lab,side,len(v),v['isin'].nunique(),v.oltre_giorno.sum(),v.senza.sum(),v.anomalia.sum(),v.oltre1.sum(),v.frazione.max(),v.multiplo.max(),v.esborso.sum()])
pd.DataFrame(details,columns='insieme sc k periodo lato n isin oltre_giorno assente barra_invalida oltre_1 max_giorno max_med20 controvalore'.split()).to_csv(r/'volumi.csv',index=False,float_format='%.10g')
z=df[df.oltre_giorno|df.anomalia|df.senza].copy();z['symbol']=z['isin'].map(cat.symbol);z.to_csv(p/'anomalie.csv',index=False)
print(z.query("g=='FULL' and sc=='base'")[['k','data','symbol','volume','lato','quota','valida']])
print('estremi',quote.istante.min(),quote.istante.max())
