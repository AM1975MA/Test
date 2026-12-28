"""Verifica retrospettiva. I due ETF e il giorno sono stati identificati dagli esiti."""
from diagnosi import *
m='TR';q=conto.carica(m);d=pd.DatetimeIndex(q['dates'])
tickers=['IE00BMDKNW35','IE000XAGSCY5']
names=['DAVV.DE','BLCH.DE']
k=d.get_loc('2024-11-04')
js=[list(q['tickers']).index(t) for t in tickers]
cat=pd.read_csv(root/'W17/privato/universo.csv')
assert cat[cat.market=='TR'].set_index('ticker').loc[tickers].symbol.tolist()==names
class Override(Distance):
 def __getitem__(self,ij):
  h,j=ij;raw=super().__getitem__(ij)
  if np.ndim(h):return np.where((h==k)&np.isin(j,js),self.val[h,j],raw)
  return self.val[h,j] if h==k and j in js else raw
op,lo,pc,obs,_,_,div=conto.griglia(m,True)
ev=pd.read_csv(dest/'stop.csv')
part=ev.query("gruppo!='FULL' and area=='TR' and stato=='D' and tipo=='extra' and giorno==@k")
assert len(part)==part.gruppo.nunique()==18 and set(part.id)==set(js)
for j,tkr in zip(js,names):
 y=part[part.id==j].r5
 assert y.nunique()==1
 print(tkr,'uscite extra locali',len(y),'variazione a 5 aperture',round(y.mean(),6),'%')
rows=[];out={};err=0
for group in groups:
 with np.load(priv/(group+'_TR.npz')) as z:
  st=int(z['start']);end=len(d)-1
  years=(d[end]-d[st]).days/365.2425
  def cagr(v):return 100*((v[-1]/v[0])**(1/years)-1)
  for code,base in [('L13','D'),('T','M13')]:
   def field(name):
    x=z[code+'_'+name]
    return np.concatenate([np.repeat(x[:1],st,axis=0),x,x[-1:]])
   ids,w,mode,br,cap,shock,gate=[field(a) for a in ('ids','w','mode','stopcode','cap','shock','gate')]
   def calc(cls):
    dist=cls(m,br,gate)
    v,f,lim=sim(m,ids,w,mode,dist,cap,st,end,slip=10,intere=1,shock=shock)
    er,cash=C.check(m,st,end,v,f,dist,1,0,15,10,0.,True)
    return v,f,er
   ref,f0,r0=calc(Distance);v,f,r1=calc(Override)
   assert np.array_equal(ref,z[code]) and np.array_equal(f0,z[code+'_ord'])
   assert np.array_equal(ref[:k-st+1],v[:k-st+1])
   assert np.array_equal(f0[f0['day']<k],f[f['day']<k])
   err=max(err,r0,r1)
   def count(a):return sum((a['day']==k)&np.isin(a['id'],js)&(a['stop']==1))
   rows.append([group,code,base,cagr(ref)-cagr(z[base]),cagr(v)-cagr(z[base]),cagr(v)-cagr(ref),draw(v)-draw(ref),count(f0)-count(f),v[-1]-ref[-1]])
   out[group+'_'+code]=v;out[group+'_'+code+'_ord']=f
np.savez_compressed(dest/'evento.npz',**out)
a=pd.DataFrame(rows,columns='gruppo metodo riferimento prima dopo variazione deltaDD stop_in_meno saldo'.split())
a.to_csv(dest/'evento.csv',index=False,float_format='%.15g')
a['campo']=np.where(a.gruppo=='FULL','catalogo','panieri')
summary=[]
for keys,b in a.groupby(['campo','metodo','riferimento']):
 summary.append([*keys,len(b),b.stop_in_meno.sum(),sum(b.variazione>1.e-8),sum(b.variazione<-1e-8),b.prima.median(),b.dopo.median(),b.variazione.median(),b.deltaDD.median(),b.saldo.median()])
df=pd.DataFrame(summary,columns='campo metodo riferimento n stop_in_meno migliora peggiora delta_originale delta_modificato variazione_appaiata deltaDD saldo'.split())
df.to_csv(dest.parent/'episodio.csv',index=False,float_format='%.10g')
print('Parità di ordini e NAV di partenza',len(a),'errore massimo saldi',err)
print(df.round(4).to_string(index=False))
