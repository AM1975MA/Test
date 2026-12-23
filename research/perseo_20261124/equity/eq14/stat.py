from pathlib import Path
import pandas as pd,numpy as np
R=Path('eq14');T=Path('tmp12')
d=pd.concat([pd.read_csv(x) for x in [R/f'{t}{s}.csv' for t in ['P','F'] for s in ['base','auto']]+[R/'rose.csv']],ignore_index=True)
g=d.query('paniere==0').copy()
ref=pd.read_csv('eq13t/conti.csv');rp=pd.read_csv('eq13/sintesi.csv').query("conto=='P'")
for lab,tag,model in [('AF','AM','PARI_X'),('AX','AM','X'),('F7','CM','PARI_X'),('XM','CM','X'),('X','C','X')]:
 for area in ['USA','EU','TR','P']:
  a=g.query("area==@area and fase==@lab").set_index('scenario').sort_index()
  b=(rp.query("variante==@tag and modello==@model") if area=='P' else ref.query("area==@area and ramo==@tag and modello==@model")).set_index('scenario').sort_index()
  assert len(a)==len(b)==4 and a.index.equals(b.index)
  for c in ['cagr','dd','ordini','stop','finale','sharpe','costi']:np.testing.assert_allclose(a[c],b[c],atol=1e-8,rtol=1e-9,err_msg=area+lab+c)
  if area=='P':
   x=d.query("paniere!=0 and fase==@lab").groupby('scenario').cagr.median().sort_index()
   np.testing.assert_allclose(x,b.mediana,atol=1e-9)
assert d.errore.max()<2e-6
def save(z,k):z.to_csv(R/(k+'.csv'),index=False,float_format='%.11g')
save(g['area fase scenario finale cagr dd sharpe ordini stop costi volume_zero oltre_volume errore'.split()],'cataloghi')
y=d.query("paniere!=0");assert y.area.eq('P').all()
med=y.groupby(['fase','scenario']).agg(cagr=('cagr','median'),dd=('dd','median'),sharpe=('sharpe','median'),p10=('cagr',lambda v:v.quantile(.1)),p90=('cagr',lambda v:v.quantile(.9))).reset_index();save(med,'panieri')
pairs='AL HL,AL AP,AP AF,HL HP,HL H149,HP H149,H149 U109,HL REG,HP U109,REG U108,U108 U109,HL U109,U109 F7,F7 DIN,DIN PESI,PESI DIF,DIF XM,F7 XM,XM X,AF F7,AX XM,AX X'.split(',')
rows=[];v=[];months=[];wins=[]
for area in ['TR','P','USA','EU']:
 days=pd.DatetimeIndex(np.load(T/f"prices_{'TR' if area=='P' else area}.npz")['dates'])
 ii=np.where(~days.to_period('M').duplicated())[0]
 ret={}
 for k in g.fase.unique():
  nv=np.load(T/'ord14'/f'{area}_{k}_90_0.npz')['nav'][ii]
  ret[k]=np.diff(np.log(nv))
  for date,t in zip(days[ii],nv):months.append([area,k,date,t])
 s=g.query('area==@area').pivot(index='fase',columns='scenario',values='cagr')
 for key in pairs:
  a,b=key.split();r=ret[b]-ret[a];v.append(r)
  w=np.sort(r)[:-3]
  rows.append([area,a,b,*[s.at[b,c]-s.at[a,c] for c in ['base','costo','ritardo','congiunto']],12*r.mean(),12*w.mean(),12*r[:48].mean(),12*r[48:].mean(),(r>1e-10).sum(),(r< -1e-10).sum(),str(days[ii[r.argmax()]])[:7] if abs(r).max()>1e-10 else ''])
  if area=='P' and {a,b}<=set(y.fase):
   for t,gp in y.groupby('scenario'):
    z=gp.pivot(index='paniere',columns='fase',values='cagr')
    diff=z[b]-z[a];assert len(diff)==90
    wins.append([a,b,t,(diff>1e-10).sum(),(diff< -1e-10).sum(),diff.median(),diff.quantile(.1),diff.quantile(.9)])
v=np.array(v);gen=np.random.default_rng(14023);starts=gen.integers(0,82,(5000,14));ix=((starts[:,:,None]+np.arange(6))%82).reshape(5000,-1)[:,:82]
B=np.array([np.bincount(j,minlength=82) for j in ix])@v.T*12/82
theta=v.mean(1)*12;se=B.std(0,ddof=1);z=np.abs(B-theta)/np.maximum(se,1e-10)
crit=np.quantile(z.max(1),.95);print('crit',crit,'maxerr',d.errore.max())
res=pd.DataFrame(rows,columns='area da a delta_cagr costo ritardo congiunto log_annuo senza3 fino2023 dal2024 positivi negativi migliore'.split())
res['inferiore']=theta-crit*se;res['superiore']=theta+crit*se
save(res,'contrasti');save(pd.DataFrame(wins,columns='da a scenario sopra sotto mediana p10 p90'.split()),'diffusione')
save(pd.DataFrame(months,columns='area fase data capitale'.split()),'mesi')
save(pd.concat([pd.read_csv(R/('Italia'+s+'.csv')) for s in ['base','auto']]),'dal2022')
