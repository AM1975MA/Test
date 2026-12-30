"""Ex-post accounting on identical draws only. No path, seed, model or endpoint changes."""
from audit_noise import extract,predict,P,R,digest
from core_m import holm
from scipy.stats import ttest_1samp
import numpy as np,pandas as pd,json
def attrs(z,h):
 n=38
 y=z[:,0,:];ic=z[:,1,:].mean(1)
 scale=np.sqrt(252/h)
 sigma=np.sqrt(.95*np.expm1(h*.01**2))
 money=y.mean(1)
 known=scale*money/sigma
 sr=scale*money/y.std(1,ddof=1)
 blocks=money.reshape(-1,24).mean(1)
 omitted=(money.sum()-blocks*24)/(len(money)-24)
 skew=(np.exp(.0001*h)+2)*np.sqrt(np.expm1(.0001*h))*(1-2/20)/np.sqrt(.95)
 return dict(n=len(z),dates=n,active_bps=1.e4*money.mean(),expected_sd=sigma,observed_sd=y.std(),known_vol_SR=known.mean(),sample_SR=sr.mean(),denominator_effect=(sr-known).mean(),approx_bias=-scale*skew/(2*n),p_mean=ttest_1samp(money,0).pvalue,p_denominator=ttest_1samp(sr-known,0).pvalue,ic_mean=ic.mean(),ic_sd=ic.std(ddof=1),expected_ic_sd=(19*n)**(-.5),omit_block_min_bps=1e4*omitted.min(),omit_block_max_bps=1e4*omitted.max())
def run():
 x=json.loads((R/'confirmation.json').read_text())
 assert not x['confirmed_checks'] and all(digest(a)==b for a,b in x['sha'].items())
 rows=[];saved={}
 for h in (21,5):
  pools={m:[] for m in ['price','flow','static']}
  for seed,count,fname in [(1014,64,'noise'),(1015,256,'confirmation')]:
   rng=np.random.default_rng([42,seed,h]);history=pd.read_parquet(P/(fname+'.parquet'))
   history=history.loc[history.H==h]
   for i in range(count):
    d=rng.normal(-.5*.01**2*h,.01*np.sqrt(h),(24,65,20))
    f=rng.normal(size=(24,60,20));r=rng.normal(size=(24,60,20,3))
    x,y=extract(d,f,r)
    ret=np.expm1(d[:,27:])
    excess=ret-ret.mean(-1,keepdims=True)
    np.testing.assert_array_equal(excess,y[:,22:])
    ranks=ret.argsort(-1).argsort(-1)-9.5
    for name,k in [('price',4),('flow',6),('static',0)]:
     v=predict(x,y,k) if k else np.broadcast_to(-np.arange(20),excess.shape)
     chosen=v.argmax(-1)
     z=np.take_along_axis(excess,chosen[...,None],axis=-1)[...,0]
     ic=((v.argsort(-1).argsort(-1)-9.5)*ranks).sum(-1)/665.
     if k:
      orig=history.iloc[i*24:i*24+24]
      np.testing.assert_allclose(z.mean(1)/z.std(1,ddof=1)*np.sqrt(252/h),orig[name+'_sharpe'],atol=1.e-10,rtol=0.)
      np.testing.assert_allclose(ic.mean(1),orig[name+'_ic'],atol=1.e-10,rtol=0.)
     pools[name].append(np.stack([z,ic],1))
   print(h,seed,'identity verified',flush=True)
  for m,w in pools.items():
   a=np.concatenate(w)
   saved[m+str(h)]=a
   for sample,q in [('original',a[:1536]),('replica',a[1536:]),('pooled',a)]:
    rows.append(dict(H=h,policy=m,sample=sample,**attrs(q,h)))
 df=pd.DataFrame(rows)
 sel=df['sample']=='pooled'
 df.loc[sel,['holm_mean','holm_denominator']]=holm(df.loc[sel,['p_mean','p_denominator']].to_numpy().ravel()).reshape(-1,2)
 df.to_csv(R/'attribution.csv',index=False)
 np.savez_compressed(P/'returns.npz',**saved)
 print(df.loc[sel,['H','policy','active_bps','known_vol_SR','sample_SR','denominator_effect','approx_bias','holm_mean','holm_denominator','omit_block_min_bps','omit_block_max_bps']].round(6).to_string(index=False))
if __name__=='__main__':run()
