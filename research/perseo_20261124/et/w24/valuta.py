"""W24B. Valutazione separata dal piano principale."""
from statistica import *
assert __debug__
df=read('esecuzione')
assert len(df)==93*6*6 and not df.duplicated(['area','gruppo','scenario','metodo']).any()
assert df.erroreNAV.max()<1.e-6 and df.cassaMin.min()>=-1.e-6
summarize(df,'B')
pairs=[('DB','D_I'),('XB','XD101_I')]
c=contrast(df,pairs,'B')
# Le quantità predefinite sono confrontate con il proprio caso base.
add=[(n+'_prima',n) for n in ('D_I','XD101_I')]
labels=list(dict.fromkeys([k for couple in pairs+add for k in couple]))
inference(pairs+add,labels,'B','ex_')
liq=scope(df).groupby(['ambito','area','scenario','metodo']).agg({'acquisti':'sum','volume_assente':'sum','oltre_volume':'sum','oltre_mediana':'sum','oltre_uno':'sum','esborso':'median','limitati':'sum','ridotti_cassa':'sum','rinvii':'sum'})
save(liq.reset_index(),'liquiditaB')
r=[];scale=[]
for (area,kind),s in scope(df).groupby(['area','ambito']):
 a=s.set_index(['metodo','scenario','gruppo']).select_dtypes('number').sort_index()
 for x,y in pairs:
  for sc in df.scenario.unique():
   u=a.loc[x,sc,:];v=a.loc[y,sc,:]
   z=u.senza2026-v.senza2026
   r.append([area,kind,x,y,sc,z.median(),(z>1.e-8).sum(),(z< -1.e-8).sum(),u.senza2026.median(),v.senza2026.median()])
 for x in df.metodo.unique():
  for alt,base in [('prima','base'),('volume','prima')]:
   v=a.loc[x,alt,:]-a.loc[x,base,:]
   scale.append([area,kind,x,alt,base,*v[['CAGR','maxDD','ordini','costi','saldo','senza2026']].median(),(v.CAGR>1e-8).sum()])
save(r,'senza2026B','area ambito variante riferimento scenario delta meglio peggio CAGR_variante CAGR_riferimento')
save(scale,'dimensionamento','area ambito metodo variante controllo delta deltaDD deltaOrdini deltaCosti deltaSaldo deltaSenza2026 meglio')
for x,y in pairs:
 t=c.query("area=='TR' and ambito=='panieri' and variante==@x").set_index('scenario')
 b=t.loc['base']
 print(x,'contro',y,'ordini',b.deltaOrdini,'costi',b.deltaCosti,'calo',b.deltaDD,'crescita',b.delta,'criterio',b.deltaOrdini<0 and b.deltaCosti<0 and b.deltaDD>=-1.e-8 and t.loc[['base','ritardo','severo'],'delta'].min()>1.e-8)
