from inventario import *
import hashlib
f=pd.read_csv(T/'rettifiche.csv')
s=pd.read_csv(T/'scambi.csv');s['area']='TR';s['codice']=s['isin'];s['tipo']=s.azione;s['fonte']='FT + OLC'
h=pd.concat([f,s],ignore_index=True);cols=['open','high','low','close','volume']
assert not h.duplicated(['area','codice','data']).any()
print('variazioni',h.groupby(['area','tipo']).size(),h.symbol.nunique(),h.drop_duplicates(['isin','data']).shape)
audit=[];det=[];empty=[];out=T/'pronti';out.mkdir(exist_ok=True)
for m in ['TR','EU','USA']:
 y=carica(m);z=dict(np.load(T/('TR2.npz' if m=='TR' else m+'.npz')))
 k=h[h.area==m].copy();days=pd.DatetimeIndex(y['dates']);names=pd.Index(y['names']);i=days.get_indexer(k.data);j=names.get_indexer(k.codice)
 assert (i>=0).all() and (j>=0).all()
 for col in cols:
  k['prima_'+col]=y[col][i,j]
  np.testing.assert_allclose(z[col][i,j],k[col].values,atol=1.e-9,rtol=1.e-10,equal_nan=True)
  y[col][i,j]=z[col][i,j];np.testing.assert_equal(y[col],z[col])
 assert days.is_monotonic_increasing and days.is_unique and names.is_unique
 valid=k[k.tipo!='esclusa']
 # Prezzi nominali sulla stessa scala. Per convenzione U92 l'apertura ha il coefficiente del giorno prima, la chiusura quello del giorno stesso.
 assert (valid.volume>0).all() and (valid.l<=valid[['o','c']].min(1)+1.e-6).all() and (valid.h>=valid[['o','c']].max(1)-1.e-6).all()
 inco=valid[(valid.low>valid.open+2.e-6)|(valid.high<valid.open-2.e-6)]
 assert set(zip(inco.symbol,inco.data))<=set([('CEBX.DE','2024-05-16'),('CEBW.DE','2024-06-13')])
 for row in inco.itertuples():
  assert np.load(T/'olc.npy',mmap_mode='r')[days.get_loc(row.data),names.get_loc(row.codice),5]>0
 audit.append(k)
 use=days<='2026-11-02';np.savez_compressed(out/(m+'.npz'),**{key:x[use] if key!='names' else x for key,x in z.items()})
 hist=carica(m);p=hist['close']>0;need=~p&np.maximum.accumulate(p,0)&np.maximum.accumulate(p[::-1],0)
 symbol=cat.loc[names].symbol.values if m=='TR' else names
 for d in ['2023-12-04','2023-12-05','2023-12-06','2025-10-24','2026-03-06']:
  if pd.Timestamp(d) not in days:continue
  t=days.get_loc(d)
  det.append([m,d,p[t].sum(),need[t].sum(),(need[t]&(z['close'][t]>0)).sum(),(need[t]&~(z['close'][t]>0)).sum(),(z['close'][t]>0).sum()])
  for u in np.flatnonzero(need[t]&~(z['close'][t]>0)):empty.append([m,names[u],symbol[u],d])
df=pd.concat(audit).sort_values(['area','symbol','data']);df.to_csv(T/'variazioni.csv',index=False)
print('presenze',pd.crosstab(df.tipo,np.isfinite(df.prima_close)))
print('uniche',df.drop_duplicates(['isin','data']).tipo.value_counts())
k=pd.DataFrame(det,columns='area data presenti vuoti aggiunte residui finali'.split());k.to_csv(R/'sedute_finali.csv',index=False);print(k)
d=pd.DataFrame(empty,columns='area codice symbol data'.split());u=pd.read_csv(T/'cinque_date.csv');d=d.merge(u,how='left');d['esito']=d.esito.fillna('senza seconda fonte')
d.to_csv(T/'residui.csv',index=False);print(pd.crosstab(d.area,d.esito).to_string())
v=pd.read_csv(T/'disaccordi.csv');v=v.merge(df[['area','codice','data','tipo']],how='left')
is_split=(v.symbol=='6AQQ.DE')&(abs(v.oFT-v.oOLC/60)<=.0052)&(abs(v.cFT-v.cOLC/60)<=.0052)
v.loc[is_split,'tipo']='scala 1 a 60'
print('scala',is_split.sum())
v['tipo']=v.tipo.fillna('da verificare');v.to_csv(T/'conflitti.csv',index=False)
print('residui',v[v.tipo=='da verificare'].groupby('area').size())
syms=pd.read_csv(T/'universo.csv').symbol.unique()
lst=[]
for sym in syms:
 a=T/'ft'/(sym[:-3]+'_full.csv.gz');y=T/'yahoo'/(sym+'.csv.gz');ok=sym.endswith('.DE') and a.is_file()
 lst.append([sym,ok,y.exists(),(T/'ft'/(sym[:-3]+'.txt')).read_text().splitlines()[-1] if ok else '',f'https://markets.ft.com/data/etfs/tearsheet/historical?s={sym[:-3]}:GER:EUR' if ok else '',hashlib.sha256(a.read_bytes()).hexdigest() if ok else '',hashlib.sha256(y.read_bytes()).hexdigest() if y.exists() else ''])
p=pd.DataFrame(lst,columns='ticker FT Yahoo nome_FT URL_FT sha_FT sha_Yahoo'.split());p.to_csv(T/'fonti.csv',index=False);print('sources',len(p),p.FT.sum(),p.Yahoo.sum(),(~p.FT&~p.Yahoo).sum())
