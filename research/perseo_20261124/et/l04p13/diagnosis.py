from run import *
out=[]
for area in ['TR','USA','EU']:
 df=pd.read_csv(root/(area+'_samples.csv.gz'))
 df=df[df.date>='2024'].copy()
 for phase in ['cc','oc','gap']:
  fields=['forward','inverse','placebo','own','catchup','reversal']
  x=pd.DataFrame({k:(df['cc_'+k]-df['oc_'+k] if phase=='gap' else df[phase+'_'+k]) for k in fields})
  x['vs_inverse']=x.forward-x.inverse
  x['vs_placebo']=x.forward-x.placebo
  x=x.groupby(df.date).mean().dropna()
  mo=pd.to_datetime(x.index).to_period('M')
  sums=x.groupby(mo).sum().to_numpy();cnt=x.groupby(mo).size().to_numpy();n=len(cnt)
  for L in [3,6]:
   rng=np.random.default_rng(814+L)
   idx=((rng.integers(0,n,size=(10000,ceil(n/L),1))+np.arange(L))%n).reshape(10000,-1)[:,:n]
   bs=sums[idx].sum(1)/cnt[idx].sum(1)[:,None]
   for j,k in enumerate(x):
    out.append([area,phase,k,L,len(x),x[k].mean(),*np.quantile(bs[:,j],[.005,.995]),*[x[k][mo.year==yr].mean() for yr in [2024,2025,2026]]])
pd.DataFrame(out,columns='area phase measure block weeks mean lo hi y24 y25 y26'.split()).to_csv(root/'diagnosis.csv',index=False)
