from inventario import *
x=np.load(T/'olc.npy',mmap_mode='r')
p=dict(np.load(T/'TR.npz'));c=cat.loc[p['names']];d=pd.DatetimeIndex(p['dates'])
log=[];sums=[]
for pair,lo,hi in [(('UINF','EUIN'),'2024-11-13','2026-11-02'),(('CEBX','CEBW'),'2024-03-01','2024-06-14')]:
 for s,s2 in (pair,pair[::-1]):
  i,j=[c.index.get_loc(c[c.symbol==k+'.DE'].index[0]) for k in (s,s2)]
  f=pd.read_csv(T/'ft'/(s+'_full.csv.gz'),index_col=0,parse_dates=True).reindex(d)
  period=(d>=lo)&(d<=hi)
  r=x[:,j,:5].copy()
  q=f.to_numpy()
  cross=(np.abs(r[:,:4]-q[:,:4])<=.0052).all(1)
  have=period&(q[:,4]>0)
  print(s,period.sum(),have.sum(),(have&cross).sum(),((q[:,4]==r[:,4])&have).sum(),np.count_nonzero(have&~cross&np.isfinite(r[:,3])))
  # Retain exact nominal precision where all four prices match at FT precision.
  close_ratio=pd.Series(x[:,i,8]/x[:,i,3]).ffill().bfill().values
  assert abs(close_ratio[period]-1).max()<1.e-6 if s in ['UINF','EUIN'] else close_ratio[period].min()>.90
  same=(np.abs(x[:,i,:4]-q[:,:4])<=.0052).all(1)
  assert (have&cross).sum()>=.98*have.sum() and (same&have).sum()<.25*have.sum()
  for k in np.flatnonzero(period):
   old=np.array([p[n][k,i] for n in ('open','high','low','close','volume')])
   valid=have[k];data=r[k].copy() if cross[k] else q[k].copy()
   if not valid:data[:]=np.nan
   if valid:
    data[4]=q[k,4]
    assert data[2]>0 and data[2]<=min(data[0],data[3])+.000001 and data[1]>=max(data[0],data[3])-.000001
   adj=data.copy();adj[0]*=close_ratio[k-1];adj[1:4]*=close_ratio[k]
   for col,v in zip(['open','high','low','close','volume'],adj):p[col][k,i]=v
   if np.allclose(old,adj,equal_nan=True):continue
   log.append([d[k],c.index[i],s+'.DE',s2+'.DE','scambio' if valid else 'esclusa',*data,*adj,*old])
  sums.append([s,lo,hi,have.sum(),(have&cross).sum(),(have&(r[:,4]==q[:,4])).sum()])
pd.DataFrame(log,columns='data isin symbol opposto azione o h l c v open high low close volume old_open old_high old_low old_close old_volume'.split()).to_csv(T/'scambi.csv',index=False)
pd.DataFrame(sums,columns='ticker dal al positive ohlc_incrociati volume_incrociato'.split()).to_csv(R/'controllo_incroci.csv',index=False)
np.savez(T/'TR2.npz',**p)
