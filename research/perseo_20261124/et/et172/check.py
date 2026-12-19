import pandas as pd,numpy as np
from pathlib import Path
D=Path('et172');rows=[]
for m in ['USA','EU','TR']:
 s=pd.read_csv(D/f'account_{m}.csv');assert len(s)==392 and s.err.max()<1e-6
 u=pd.concat([s.query('seed<0'),pd.read_csv(D/'extra.csv').query('m==@m')])
 for row in u.itertuples():
  v=pd.read_csv(D/f'nav_{m}_{row.k}_{row.sc}.csv',index_col=0,parse_dates=True).nav
  v=v.loc['2024':];years=(v.index[-1]-v.index[0]).days/365.2425
  assert abs((v.iloc[-1]/v.iloc[0])**(1/years)-1-row.cagr)<1e-9 and abs((v/v.cummax()-1).min()-row.maxdd)<1e-9
  if row.sc!='base':continue
  rnd=s[(s.seed>=0)&(s.k==row.k)].cagr
  cost=u[(u.sc=='cost')&(u.k==row.k)].cagr.iloc[0]
  returns=v.resample('YE').last().to_numpy();returns=returns/np.r_[v.iloc[0],returns[:-1]]-1
  rows.append([m,row.k,row.cagr,row.maxdd,cost,rnd.median() if len(rnd) else np.nan,*returns])
 for k in (5,10,20):
  a=np.load(D/f'{m}{k}.npy',mmap_mode='r')
  assert np.allclose(a[:,5:8].sum(1),a[:,8],equal_nan=True)
  if k==5:
   old=np.load(f'et168/pred_{m}.npz')['a']
   assert np.allclose(np.expm1(a[:,8]),old[:,4],equal_nan=True)
summary=pd.DataFrame(rows,columns='m k cagr maxdd cost random y24 y25 y26_partial'.split())
summary.to_csv(D/'summary.csv',index=False)
print((summary.set_index(['m','k'])*100).round(2))
