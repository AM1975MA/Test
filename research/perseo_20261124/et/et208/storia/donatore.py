"""Verifica della sorgente U90 condizionata al nastro U87 di U44. Non alimenta i modelli ET208."""
from pathlib import Path
import numpy as np,pandas as pd,sys
D=Path('workhist');F=D/'orig/Perseo_F29/frozen';P=F/'project'
R=Path('et208/storia'); BM='IE00B5BMR087'
def combinato(t):
 def read(f):
  z=pd.read_csv(f,parse_dates=['date'],float_precision='round_trip')
  return z[z.market=='TR']
 root=P/'u87_esecuzione' if t=='NASTRO' else D
 x=read(root/(t+'_STORIA.csv.gz'));y=read(root/(t+'_CODA_TR.csv.gz'))
 return pd.concat([x[x.date<'2026-07-01'],y[y.date>='2026-07-01']],ignore_index=True)
def get():
 anag=combinato('GIORNI').set_index('date')
 lines=combinato('NASTRO')
 names=pd.Index(sorted(lines.ticker.unique()))
 def mat(col,v=np.nan):
  m=lines.pivot(index='date',columns='ticker',values=col).reindex(index=anag.index,columns=names)
  return m.where(m.notna(),v).to_numpy()
 t=(anag,names,mat('mark'),mat('observed',False).astype(bool),mat('core_weight',0.),mat('stop_fill'),None)
 return t
def orders(method):
 x=pd.read_csv(P/'u90/risultati/ORDINI_TR.csv.gz',parse_dates=['date'])
 return x.query('method==@method and bps==15 and lag==0').copy()
def plans(cut=None,alter=False):
 x=pd.read_csv(D/'SEGNALI.csv',parse_dates=['date','known','local_known'])
 assert (x.known<x.date).all() and (x.local_known.dropna()<x.loc[x.local_known.notna(),'date']).all()
 y=pd.read_csv(D/'SEGNALI_TR.csv',parse_dates=['date','known','last_price'])
 assert y.last_price.dropna().lt(y.date).loc[y.last_price.notna()].all()
 pd.testing.assert_frame_equal(x[['date','known','a','b']],y[['date','known','a','b']])
 z=x.set_index('date');z['target']=np.where((z['corr']>=.8)&(~z.confirmed)&z.broad_trend.notna(),.5,1.)
 z['target_benchmark']=np.where((z.target==.5)&(z.broad_trend>0),.5,0.)
 q=z[(z.target!=z.target.shift(1,fill_value=1))|(z.target_benchmark!=z.target_benchmark.shift(1,fill_value=0))]
 a=np.load(F/'corrette/TR.npz')
 cl,op=[pd.DataFrame(a[k],index=pd.DatetimeIndex(a['dates']),columns=a['names']) for k in ['close','open']]
 if cut is not None:
  if alter:
   cl.loc[cl.index>cut]=1e8;op.loc[op.index>cut]=2e8
  else:cl=cl.loc[:cut];op=op.loc[:cut]
  z=z.loc[:cut];q=q.loc[:cut];y=y[y.date<=cut]
 mom=np.log(op/cl.shift()).clip(-.1,.1)+np.log(cl/op).clip(-.1,.1)
 cal=z[['known','a','b']].copy();cal['MOMENTO']=np.nan;cal['n']=0
 for d,row in cal.dropna(subset=['a','b']).iterrows():
  h=mom.loc[mom.index<d,[row.a,row.b]].tail(63).dropna()
  cal.at[d,'n']=len(h)
  if len(h)>=50 and abs(h.sum().diff().iloc[-1])>1e-12:cal.at[d,'MOMENTO']=float(h.sum().iloc[0]>h.sum().iloc[1])
 np.testing.assert_equal(cal.MOMENTO.values,y.MOMENTO.values)
 np.testing.assert_equal(cal.n.values,y.observations.values)
 cal['n_orig']=y.observations.values
 return q[['known','target','target_benchmark']],cal
def compute(t,method,cal,book):
 anag,names,marks,obs,wt,stop,_=t
 wt=wt.copy();anag=anag.copy()
 if method!='U75':
  pair=None
  for i,d in enumerate(anag.index):
   if d in cal.index:
    r=cal.loc[d]
    pair=None if pd.isna(r.MOMENTO) else (names.get_loc(r.a),names.get_loc(r.b),r.MOMENTO)
   if pair and (anag.regular.iloc[i] or d in cal.index):
    a,b,f=pair
    if min(wt[i,a],wt[i,b])>1e-10:
     anag.iloc[i,anag.columns.get_loc("regular")]=True
     avg=wt[i,a]+wt[i,b]
     wt[i,a]=avg*(2/3 if f else 1/3);wt[i,b]=avg-wt[i,a]
    elif (wt[i]>1e-8).sum()==1 and np.isfinite(stop[anag.index.get_loc(cal.index[cal.index.searchsorted(d, side="right")-1]):i,[a,b]]).any():
     wt[i,a]*=4/3 if f else 2/3;wt[i,b]*=2/3 if f else 4/3
 env=dict(np=np,pd=pd,FEE=.0015,BENCH={'TR':BM})
 src=(P/'u87_esecuzione/storia.py').read_text()
 exec(src[src.index('def rebalance('):src.index('def check_parent(')],env)
 return env['simulate']('TR',(anag,names,marks,obs,wt,stop,None),book)
