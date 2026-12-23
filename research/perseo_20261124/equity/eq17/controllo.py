from inventario import *
b=pd.read_pickle(T/'B/fit')
a=pd.read_csv('orig/Perseo_F29/frozen/m6/results/pair_forecasts.csv.gz',parse_dates=['date','known','end'])
k=['market','date','a','b'];a=a.sort_values(k).reset_index(drop=True);b=b.sort_values(k).reset_index(drop=True)
assert len(b)==33304 and a[k].equals(b[k])
maxerr=0
for v in ['pr','pd','y','dd','active']:
 np.testing.assert_allclose(a[v],b[v],atol=2.e-12,rtol=0)
 if v!='active':maxerr=max(maxerr,np.nanmax(abs(a[v]-b[v])))
ix=np.load('tmp12/panieri_id.npy')
h=np.load('tmp16/H/plans_TR_D.npz')['plan'][ix];r=np.load(T/'B/plans_TR_D.npz')['plan'][ix]
assert np.array_equal(h[:,:,6],r[:,:,6])
active=h[:,:,6]>0
assert np.array_equal(h[active,:2],r[active,:2])
print('baseline',len(b),maxerr,active.sum())
rows=[]
for tag in 'BQFG':
 p=np.load(T/tag/'plans_TR_D.npz')['plan'][ix];sel=p[:,:,6]>0
 df=pd.read_pickle(T/tag/'fit')
 for m in ['TR','EU','USA']:
  x=df[df.market==m]
  rows.append([tag,m,len(x),x.date.nunique(),int(x.groupby('date').active.all().sum()),int(sel[-1].sum()) if m=='TR' else None,int(sel[:-1].sum()) if m=='TR' else None])
 if tag=='G':
  assert not sel[-1,[89,101]].any()
  print('scambi G',np.flatnonzero(sel[-1]))
q=pd.DataFrame(rows,columns='base mercato coppie piani attivi scambi_catalogo_TR scambi_90_TR'.split())
q.to_csv(R/'controlli.csv',index=False);print(q.to_string(index=False))
