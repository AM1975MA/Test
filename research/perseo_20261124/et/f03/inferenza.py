from pathlib import Path
import numpy as np,pandas as pd
P=Path('esiti')
areas=['TR','USA','EU']
def read(n):return pd.concat([pd.read_csv(P/f'{m}_{n}.csv') for m in areas],ignore_index=True)
def write(x,n):x.to_csv(P/(n+'.csv'),index=False,float_format='%.10g')
k=['area','scenario','cassa'];t=k+['gruppo','ramo']
c=read('percorsi');r=read('replica');a=read('mesi')
assert len(c)==1872*4 and len(a)==1872*82 and len(r)==558 and not c.duplicated(t+['periodo']).any()
all82=c[c.periodo=='intero'].set_index(t)
wide=a.pivot(index=t,columns='mese',values='log_pct')
np.testing.assert_allclose(wide.sum(axis=1),100*np.log(all82.loc[wide.index].finale/10000),atol=1e-8)
assert (c.query("periodo=='intero' and cassa=='prenotata'").oltre_cap==0).all()
write(c[c.gruppo=='FULL'],'cataloghi')
write(c[c.gruppo!='FULL'],'sottopanieri')
write(r,'ripetizione')
q=c.query("gruppo!='FULL'")
rows=[]
for keys,g in q.groupby(k+['periodo']):
 x=g.set_index(['ramo','gruppo'])[['CAGR','MaxDD','Calmar','Sortino']]
 for bench in ['BP','R','M126','H_modoBP']:
  y=x.loc['H']-x.loc[bench]
  assert len(y)==30
  rows.append(dict(zip(k+['periodo'],keys),contro=bench,**{'mediana_'+l:y[l].median() for l in y},**{'vince_'+l:(y[l]>1e-9).sum() for l in y},entrambe=((y.Calmar>1e-9)&(y.Sortino>1e-9)).sum(),negative=((y.Calmar< -1e-9)&(y.Sortino< -1e-9)).sum(),p25_delta_CAGR=y.CAGR.quantile(.25),p75_delta_CAGR=y.CAGR.quantile(.75)))
write(pd.DataFrame(rows),'meta')
D=wide.xs('FULL',level='gruppo')
cat=[];ser={};extra=[]
for (m,sc,e),d in D.groupby(level=k,sort=True):
 d=d.droplevel(k)
 for b in ['BP','R','M126','ETF','H_modoBP']:
  u=d.loc['H']-d.loc[b]
  ser[(m,sc,e,b)]=u.to_numpy()
  h=d.loc['H'];z=d.loc[b]
  def ex(s,x):return 100*np.expm1(s.drop(x).mean()*.12)
  may='2026-05'
  cat.append(dict(area=m,scenario=sc,cassa=e,contro=b,log_tot=u.sum(),log_pre2026=u.iloc[:72].sum(),log_2026=u.iloc[72:].sum(),log_maggio=u[may],log_senza_maggio=u.sum()-u[may],log_senza_migliore=u.sum()-u.max(),log_senza_top3=u.sum()-u.nlargest(3).sum(),mese_max=u.idxmax(),log_max=u.max(),mese_min=u.idxmin(),log_min=u.min(),CAGR12_H_senza_maggio=ex(h,may),CAGR12_B_senza_maggio=ex(z,may),CAGR12_diff_senza_maggio=ex(h,may)-ex(z,may),positivi=(u>1e-10).sum(),negativi=(u< -1e-10).sum()))
  if b=='BP':
   for yr in sorted(set(col[:4] for col in u.index)):
    t0=u.index.str.startswith(yr)
    extra.append(dict(area=m,scenario=sc,cassa=e,anno=yr,mesi=t0.sum(),H=100*np.expm1(h[t0].sum()/100),BP=100*np.expm1(z[t0].sum()/100),delta_log=u[t0].sum()))
write(pd.DataFrame(cat),'concentrazione')
write(pd.DataFrame(extra),'anni')
bands=[]
for period,s in [('intero',slice(None)),('dal2024',slice(48,None)),('fino2025',slice(0,72))]:
 x=np.array(list(ser.values())).T[s]
 n=x.shape[0]
 for block in (3,6,12):
  rng=np.random.default_rng(29032026)
  st=rng.integers(n,size=(10000,(n+block-1)//block))
  idx=((st[:,:,None]+np.arange(block))%n).reshape(len(st),-1)[:,:n]
  freq=np.zeros((len(st),n),dtype=np.int16)
  np.add.at(freq,(np.arange(len(st))[:,None],idx),1)
  assert (freq.sum(1)==n).all()
  est=x.mean(0)*12
  boots=(freq@x)*(12/n)
  se=boots.std(0,ddof=1)
  assert (se>0).all()
  maxT=np.max(abs((boots-est)/se),axis=1)
  crit=np.quantile(maxT,.95,method='higher')
  for j,key in enumerate(ser):
   bands.append(dict(zip(k+['contro'],key),periodo=period,blocco=block,mesi=n,contrasti=x.shape[1],log_annuo=est[j],se=se[j],critico=crit,basso=est[j]-crit*se[j],alto=est[j]+crit*se[j],p_maxT=(1+(maxT>=abs(est[j]/se[j])).sum())/10001))
write(pd.DataFrame(bands),'bande')
# I rapporti di patrimonio utilizzano frequenze mensili, inclusa la chiusura del mese all’apertura successiva.
write(a.query("gruppo=='FULL'").pivot(index=k+['mese'],columns='ramo',values='log_pct').reset_index(),'mesi_cataloghi')
write(c.query("periodo=='intero'").groupby(k,as_index=False).agg(percorsi=('ramo','size'),scarto_max=('scarto_nav','max'),cassa_min=('cassa_min','min'),ordini=('ordini','sum'),oltre_cap=('oltre_cap','sum'),oltre_volume=('oltre_volume','sum')),'controlli')
print('OK',len(c),len(a),len(r),len(bands))
