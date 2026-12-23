from fattori import *
rows=[]
for tag in ['A','C']:
 r=O/tag
 g=pd.read_csv(r/'sintesi.csv')
 p=pd.read_csv(r/'fasi.csv')
 for h,x in g[g.scenario.eq('base')].groupby('conto'):
  a=np.load(T/tag/(h+'.npz'))['nav'][:,:,0]
  dates=pd.to_datetime(pd.read_csv(r/'mesi.csv').data.unique())
  assert len(dates)==83
  y=(dates[79]-dates[13]).days/365.2425
  c=(a[:,:,79]/a[:,:,13])**(1/y)-1
  for i,t in enumerate(x.itertuples()):
   d=p[(p.conto==h)&(p.modello==t.modello)].set_index('periodo')
   record=dict(ramo=tag,conto=h,modello=t.modello,inizio=d.loc['aggiunto','cagr'],recente=d.loc['EQ10','cagr'],cagr=t.cagr,dd=t.dd,sharpe=t.sharpe,sortino=t.sortino,mediana=t.med_cagr,finale=t.finale,ordini=t.ordini,zero=t.volume_zero,oltre=t.oltre_volume,cagr66=c[90,i],mediana66=np.median(c[:90,i]),vince66=sum(c[:90,i]>c[:90,0]+1e-10))
   rows.append(record)
 if tag=='A':print('U19',dates[13],dates[79])
z=pd.DataFrame(rows);z.to_csv(O/'riepilogo.csv',index=False)
print(z[z.conto=='P'].round(5).to_string(index=False))
# Confronto successivo alle simulazioni, esclude EQ11 da tutte le stime.
f=[]
for x,y in [('A','C'),('C','11'),('A','11')]:
 a,b=[np.load((T/t if t!='11' else Path('tmp11'))/'segnali.npz') for t in (x,y)]
 np.testing.assert_array_equal(a['masks'],b['masks'])
 same=(a['picks'][:,:,:,None]==b['picks'][:,:,None,:]).any(axis=-1).sum(axis=-1)
 for z,i in [('catalogo',same[-1]),('panieri',same[:-1])]:f.append([x,y,z,i.size,*np.bincount(i.ravel(),minlength=3),sum(a['plans']==b['plans'])])
print(f)
pd.DataFrame(f,columns='base confronto campione n zero uno due date_uguali'.split()).to_csv(O/'coppie.csv',index=False)
