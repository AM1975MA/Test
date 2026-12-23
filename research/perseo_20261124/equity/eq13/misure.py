from pathlib import Path
import numpy as np,pandas as pd
R=Path('eq13')
def save(rows,name):
 f=pd.DataFrame(rows);f.to_csv(R/(name+'.csv'),index=False,float_format='%.12g');return f
p=pd.concat([pd.read_csv(R/('conti_'+k+'.csv')) for k in 'AC'],ignore_index=True)
m=np.load('esecuzione/A/segnali.npz')['m']
days=pd.DatetimeIndex(np.load('tmp12/prices_TR.npz')['dates'])[m]
dates=days[:-1].strftime('%Y-%m')
years=(days[-1]-days[0]).days/365.2425
assert len(p)==16016 and p.errore.max()<2e-6
rows=[];mths=[];series={}
for (v,c),g in p.groupby(['variante','conto']):
 a=np.load(R/(v+'_'+c+'.npz'));nav=a['nav']
 np.testing.assert_array_equal(g.ordini,a['sizes'])
 np.testing.assert_allclose(nav[:,-1],g.finale,atol=1e-6,rtol=0)
 np.testing.assert_allclose((nav[:,-1]/10000)**(1/years)-1,g.cagr,atol=1e-10)
 for (b,s),idx in g.groupby(['modello','scenario']).indices.items():
  t=g.iloc[idx];assert len(t)==91 and t.paniere.iloc[-1]==0
  z=t.iloc[-1];series[v,c,b,s]=np.diff(np.log(nav[idx]),axis=1)
  row=dict(variante=v,conto=c,modello=b,scenario=s)
  mths.extend(dict(row,data=d.date(),capitale=val) for d,val in zip(days,nav[idx[-1]]))
  rows.append(dict(row,**z['finale cagr dd minimo ordini stop costi oltre_volume volume_zero avvisi sharpe sortino rotazione cassa'.split()].to_dict(),mediana=t.cagr[:-1].median(),dd_med=t.dd[:-1].median(),positivi=(t.cagr[:-1]>0).sum()))
f=save(rows,'sintesi');save(mths,'mesi')
print(f.query("scenario=='base' and conto=='P'")[['variante','modello','cagr','dd','mediana','dd_med','ordini','volume_zero']].to_string(index=False))
pairs=[('nomi','CM','AM','PARI_X'),('revisioni','C','CM','X'),('totale','C','A','X')]
for b in ['X','UNICA','UO','PARI_D','PARI_X']:
 for u,v in [('AM','A'),('CM','AM'),('C','CM'),('C','A')]+([('CR','CM'),('C','CR')] if b.startswith('PARI') else []):
  if not any((u,v,b)==x[1:] for x in pairs):pairs.append((u+'-'+v+'_'+b,u,v,b))
comp=[];detail=[];bands=[];omit=[]
def cg(x):return np.expm1(x/years)
for i,(label,u,v,b) in enumerate(pairs):
 for c in ['P','L']:
  for s in ['base','costo','ritardo','congiunto']:
   h=p.query("conto==@c and scenario==@s and modello==@b")
   left=h[h.variante==u];right=h[h.variante==v]
   np.testing.assert_array_equal(left.paniere,right.paniere)
   x,y=series[u,c,b,s],series[v,c,b,s]
   dx=x.sum(1);dy=y.sum(1)
   dif=cg(dx)-cg(dy);dd=left.dd.values-right.dd.values
   win=x-y
   top=np.argsort(win,axis=1)[:,-3:]
   def trim(z):return cg(z.sum(1)-np.take_along_axis(z,top,axis=1).sum(1))
   wo=trim(x)-trim(y)
   one=cg(dx[:,None]-x)-cg(dy[:,None]-y)
   comp.append(dict(confronto=label,conto=c,scenario=s,modello=b,dopo=u,prima=v,catalogo=dif[-1],mediana=np.median(dif[:-1]),vittorie=sum(dif[:-1]>1e-10),dd=dd[-1],mediana_dd=np.median(dd[:-1]),min_senza_uno=one[-1].min(),migliori=' '.join(dates[top[-1,::-1]]),senza_tre=wo[-1],mediana_senza_tre=np.median(wo[:-1]),vittorie_senza_tre=sum(wo[:-1]>1e-10),mesi_positivi=sum(win[-1]>1e-10)))
   if c=='P' and s=='base':
    detail.extend(dict(confronto=label,mese=d,log_relativo=win[-1,j],senza_mese=one[-1,j],mediana_senza_mese=np.median(one[:-1,j])) for j,d in enumerate(dates))
g=save(comp,'confronti');save(detail,'contributi')
print(g.query("conto=='P'").head(12).to_string(index=False))
# 6 stimatori simultanei, max-t con errore standard bootstrap marginale.
rng=np.random.default_rng(130023)
panel=np.stack([[series[k,'P',b,'base'] for k in (u,v)] for l,u,v,b in pairs[:3]])
def stats(mult):
 z=cg(mult@panel.reshape(-1,82).T).reshape(-1,3,2,91)
 d=z[:,:,0]-z[:,:,1]
 return np.stack((d[:,:,-1],np.median(d[:,:,:-1],axis=2)),axis=-1).reshape(-1,6)
point=stats(np.ones((1,82)))[0]
for L in [6,3,12]:
 pick=(rng.integers(0,82,(12000,(82+L-1)//L,1))+np.arange(L))%82
 mult=np.array([np.bincount(j,minlength=82) for j in pick.reshape(12000,-1)[:,:82]],float)
 vals=stats(mult)
 sd=vals.std(0,ddof=1);q=np.quantile(np.max(abs((vals-point)/sd),axis=1),.95)
 for j,(mu,se) in enumerate(zip(point,sd)):
  bands.append(dict(blocco=L,confronto=pairs[j//2][0],misura=['catalogo','mediana'][j%2],stima=mu,inf=mu-q*se,sup=mu+q*se,errore=se,critico=q))
print(save(bands,'bande').to_string(index=False))
o=pd.read_csv(R/'omissioni.csv');z=f.query("variante=='C' and conto=='P' and scenario=='base' and modello=='X'").iloc[0]
o['effetto']=z.cagr-o.cagr
print(o[['omessa','cagr','effetto']].sort_values('effetto').to_string(index=False))
audit=dict(conti=len(p),ordini=p.ordini.sum(),max_errore=p.errore.max(),conti_EQ12=2*2*3*4*91,prefissi=4*len(f),mesi=len(dates),omissioni=len(o))
save([audit],'audit');print(audit)
