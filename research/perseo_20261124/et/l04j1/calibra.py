import numpy as np,pandas as pd
D=np.load('Perseo_J1_input.npz')
def data(m):
 return (D[m+k] for k in ('t','f','B','y','fam','cuts','groups','bits','dates'))
def monthly(t,y,fa,a):
 i=np.flatnonzero(a&np.isfinite(y)&(np.abs(y)>=.03))
 key=t[i]*(1+fa.max())+fa[i]
 w=1/np.bincount(key)[key]
 n=np.bincount(t[i],w,minlength=34)
 return np.divide(np.bincount(t[i],w*(y[i]>0),minlength=34),n,out=np.full(34,np.nan),where=n>0)
if __name__=='__main__':
 rows=[]
 for m in ['TR','USA','EU']:
  t,f,B,y,fa,cuts,groups,bits,dates=data(m)
  assert (cuts[2:]-cuts[:-2]>=20).all()
  for g in ['cat','F7','O_dec','O_10']:
   a=(bits[-1]>>list(groups).index(g))&1>0
   u=monthly(t,y,fa,a)
   for k,c in enumerate(cuts):
    ix=(cuts+19<c)&np.isfinite(u);n=ix.sum()
    base=f[t==k][0];q=(12*base+u[ix].sum())/(12+n)
    assert 0<q<1
    # Refit from truncated history.
    past=monthly(t,y,fa,a&(cuts[t]+19<c))
    assert np.isclose(q,(12*base+np.nansum(past))/(12+np.isfinite(past).sum()))
    rows.append([m,g,k,dates[k],n,base,q])
 pd.DataFrame(rows,columns='area group k date n f Q'.split()).to_csv('J1b_lock.csv',index=False)
