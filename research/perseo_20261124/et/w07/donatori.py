"""Rigenerazione del donatore U90 sulle tre aree da nastro U87 e segnali U75."""
from pathlib import Path
import pandas as pd,numpy as np,sys,warnings
warnings.filterwarnings('ignore',category=FutureWarning)
sys.path.insert(0,'et208/storia')
import donatore as d
B=Path('W07');F=d.F;P=d.P
allx=pd.read_csv('W06/ingressi/U75.csv',parse_dates=['date','known','local_known'])
rows=[]
for m,bm in [('TR','IE00B5BMR087'),('USA','SPY'),('EU','SXR8.DE')]:
 env=dict(d.__dict__);env['BM']=bm
 src=Path('et208/storia/donatore.py').read_text()
 exec(src[src.index('def combinato'):].replace("'TR'","'"+m+"'").replace('CODA_TR','CODA_'+m).replace('ORDINI_TR','ORDINI_'+m),env)
 t=env['get']()
 z=allx.query("market==@m and bps==15").set_index('date')
 assert (z.known<z.index).all() and (z.local_known<z.index).all()
 z['target']=np.where((z['corr']>=.8)&(~z.confirmed)&z.broad_trend.notna(),.5,1.)
 z['target_benchmark']=np.where((z.target==.5)&(z.broad_trend>0),.5,0.)
 book=z[(z.target!=z.target.shift(1,fill_value=1))|(z.target_benchmark!=z.target_benchmark.shift(1,fill_value=0))][['known','target','target_benchmark']]
 ref=pd.read_csv((d.D if m=='TR' else B)/('SEGNALI_'+m+'.csv'),parse_dates=['known','date','last_price']).set_index('date')
 assert ref[['known','a','b']].equals(z[['known','a','b']])
 cal=z[['known','a','b']].copy()
 if m=='TR':
  _,p=d.plans();cal['MOMENTO']=p.MOMENTO
 elif Path('adm/'+m+'.npz').exists():
  a=np.load('adm/'+m+'.npz',allow_pickle=True)
  op,cl=[pd.DataFrame(a[v],index=pd.DatetimeIndex(a['dates']),columns=a['names']) for v in ['op','cl']]
  mom=np.log(op/cl.shift()).clip(-.1,.1)+np.log(cl/op).clip(-.1,.1)
  cal['MOMENTO']=np.nan
  for day,i in cal.dropna(subset=['a','b']).iterrows():
   if i.a not in mom or i.b not in mom:continue
   h=mom.loc[mom.index<day,[i.a,i.b]].tail(63).dropna()
   if len(h)>=50 and abs(h.sum().diff().iloc[-1])>1e-12:cal.at[day,'MOMENTO']=float(h.sum().iloc[0]>h.sum().iloc[1])
  print(m,'scarti momentum',cal.MOMENTO.compare(ref.MOMENTO))
 else:cal['MOMENTO']=ref.MOMENTO
 cal.to_csv(B/(m+'_mom.csv'))
 for method in ['U75','MOMENTUM_2020']:
  nav,o=env['compute'](t,method,cal,book)
  old=env['orders'](method);end=pd.Timestamp('2026-11-02')
  q=o[o.date<=end];r=old[old.date<=end]
  merged=q.merge(r,on=['date','kind','ticker'],how='outer',indicator=True,validate='1:1')
  merged['err']=abs(merged.signed_notional_x-merged.signed_notional_y)
  bad=merged[(merged._merge!='both')|(merged.err>1.e-7)]
  rows.append([m,method,len(q),len(r),len(bad),merged.err.max()])
  print(rows[-1],bad.head(2).to_string(),flush=True)
  if method=='MOMENTUM_2020':
   o.assign(method=method,bps=15,lag=0).to_csv(B/(m+'_ordini.csv'),index=False)
   o.assign(method=method,bps=15,lag=0).to_csv(B/(m+'_csv.csv'),index=False,float_format='%.14g')
   nav.to_csv(B/(m+'_donatore.csv'))
pd.DataFrame(rows,columns='area metodo ordini originali divergenze errore_massimo'.split()).to_csv(B/'audit_U90.csv',index=False)
