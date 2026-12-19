from learn import *
rng=np.random.default_rng(2165)
rows=[];agg=[]
for m in ['USA','EU','TR']:
 s=np.load(D/f'pred_{m}_B.npy');off=0
 for j in range(24,58):
  p=np.load(D/f'{m}{j}.npz');x=p['B'];y=p['yb'];L,N=y.shape
  scores=s[off:off+L*N].reshape(L,N,-1);off+=L*N
  for t in range(L):
   ix=np.where(x[t,:,0]<=0)[0]
   if len(ix)<2:continue
   for k,name in enumerate(variants):
    best=ix[scores[t,ix,k].argmax()];base=y[t,ix]
    if np.isfinite(y[t,best]) and y[t,best]!=0 and np.sum(np.isfinite(base)&(base!=0))>=2:
     base=base[np.isfinite(base)&(base!=0)]
     rows.append([m,j,name,t,int(y[t,best]>0),np.mean(base>0),y[t,best]-base.mean()])
 df=pd.DataFrame(rows,columns='m j model t hit base lift'.split())
 for model,h in df[df.m==m].groupby('model'):
  d=h.hit-h.base
  a=d.groupby(h.j).agg(['sum','count']).to_numpy();assert len(a)==34
  ix=((rng.integers(0,34,(2000,12,1))+np.arange(3))%34).reshape(2000,-1)[:,:34]
  b=a[ix].sum(1);lo,hi=np.quantile(b[:,0]/b[:,1],[.025,.975])
  agg.append([m,model,len(h),h.hit.mean(),h.base.mean(),lo,hi,h.lift.mean()*10000])
pd.DataFrame(agg,columns='market model n hit base diff_low diff_high pb'.split()).to_csv(D/'readout.csv',index=False)
df['year']=2024+((df.j-24)//12)
df.groupby(['m','model','year']).agg(n=('hit','size'),hit=('hit','mean'),base=('base','mean'),lift=('lift','mean')).to_csv(D/'yearly.csv')
df.query('t==0').groupby(['m','model']).agg(n=('hit','size'),hit=('hit','mean'),base=('base','mean'),lift=('lift','mean')).to_csv(D/'renewal.csv')
