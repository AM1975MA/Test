"""Ricalcolo da calendari espliciti degli ingressi delle protezioni UNICA. I gap sono consultati dal motore a indice h-1."""
from pathlib import Path
import numpy as np,pandas as pd
W=Path('W03');a=Path('inputs/Perseo_F29/frozen/corrette')
s=np.load(a/'USA.npz');us=pd.Series(s['close'][:,list(s['names']).index('SPY')],pd.DatetimeIndex(s['dates']))
trend=us/us.rolling(200,min_periods=150).mean()-1
vol=us.pct_change(fill_method=None).rolling(20,min_periods=15).std()*np.sqrt(252)
rows=[]
for m in ['TR','USA','EU']:
 t=np.load(a/(m+'.npz'));q=np.load('tmp12/prices_'+m+'.npz')
 d=pd.DatetimeIndex(q['dates']);ds=pd.DatetimeIndex(t['dates']);bm=str(q['bm'].item())
 first=ds.get_loc(d[0]);end=ds.get_loc(d[-1])+1
 assert np.array_equal(ds[first:end],d)
 cl,op,lo=[pd.DataFrame(t[k][:end],index=ds[:end],columns=t['names']) for k in ('close','open','low')]
 def check(key,x):
  ref=q[key];ref=ref[:,:-2] if ref.ndim==2 else ref
  np.testing.assert_allclose(ref,x,rtol=0,atol=1.e-10,equal_nan=True)
  rows.append([m,key,len(d),x.size,0])
 # max data USA strettamente anteriore a ogni data di operazione
 previous=us.index.searchsorted(d,side='left')-1
 assert (previous>=0).all() and (us.index[previous]<d).all()
 def breadth(a):return (cl>a).where(a.notna()&cl.notna()).mean(1).to_numpy()[first-1:end-1]
 danger=(trend.values[previous]<-.08)&(vol.values[previous]>.24)&(breadth(cl.shift(21))<.32)&(breadth(cl.rolling(63,min_periods=40).mean())<.32)
 check('g',np.where(danger,.66,1.))
 pc=cl.ffill().shift().loc[d];gap=op.loc[d]/pc-1
 check('PC',pc.fillna(1).values);check('C',cl.ffill().loc[d].fillna(1).values)
 check('gap',gap.fillna(0.).values)
 for key,r in [('ud1',-.01),('uneg',0)]:check(key,np.nan_to_num((gap<r).where(gap.notna()).mean(1).to_numpy(dtype=float)))
 check('observed',op.loc[d].notna().values)
 check('low_observed',lo.loc[d].notna().values)
 check('O',op.loc[d].fillna(pc).fillna(1.).values)
 check('L',lo.loc[d].fillna(pc).fillna(1.).values)
 b=cl.loc[d,bm].where(lo.loc[d,bm].notna())
 signal=((b>b.ewm(span=21,min_periods=21,adjust=False).mean())&(b>b.shift(5)))
 recovery=(signal.shift(1,fill_value=False)&signal.shift(2,fill_value=False)).values
 check('recovery',recovery);check('cooldown_rule',2*recovery)
 observed=cl.ffill().loc[d].fillna(1.).where(lo.loc[d].notna())
 past=observed.shift(1)
 check('recover',((past>past.shift(5))&(past>past.shift(1).rolling(10).max())).values)
 check('width',np.clip(2*np.sqrt(5)*np.log(past).diff().rolling(21,min_periods=18).std().values,.08,.18))
 print(m,'ok',flush=True)
pd.DataFrame(rows,columns='area campo sedute celle scarti'.split()).to_csv(W/'orologi.csv',index=False)
