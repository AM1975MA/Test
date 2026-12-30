from engine_k import *
from scipy.stats import ttest_1samp
def run():
 verified()
 rng=np.random.default_rng([42,12,5])
 t=np.arange(60)*5+64
 scores=[]
 for chunk in range(32):
  steps=1+rng.normal(0,.01,(48,t[-1]+7,60));price=steps.cumprod(1)
  r=steps[:,t[:,None]+2+np.arange(5)].prod(2)-1
  np.testing.assert_allclose(r,price[:,t+6]/price[:,t+1]-1,atol=1.e-12)
  assert (r*(ranked(r)<=10)).mean()>0
  ranks=ranked(price[:,t]/price[:,t-63]-1)
  old=np.zeros((48,60),bool);young=old.copy()
  keep=[]
  for j in range(len(t)):
   old,young=stable(ranks[:,j],old,young)
   keep.append(old)
  masks=np.stack([ranks<=10,np.stack(keep,1)],axis=-1)
  x=(r[:,:,:,None]*masks).sum(2)/10.
  scores.append(x.mean(1)/x.std(1,ddof=1)*np.sqrt(252/5))
  price[:,t[15]+1:]*=.2
  ranks2=ranked(price[:,t]/price[:,t-63]-1)
  np.testing.assert_array_equal(ranks2[:,:16],ranks[:,:16])
  old=np.zeros((48,60),bool);young=old.copy()
  for j in range(16):
   old,young=stable(ranks2[:,j],old,young)
   np.testing.assert_array_equal(old,keep[j])
 a=np.vstack(scores)
 pd.DataFrame(a,columns=['M','MP']).to_parquet(P/'confirm.parquet',index=False)
 tst,p=ttest_1samp(a,0)
 df=pd.DataFrame(dict(method=['M','MP'],paths=len(a),mean=a.mean(0),t=tst,p=p))
 df.to_csv(R/'confirmation.csv',index=False)
 print(df,flush=True)
 assert p.min()>=.05
 (R/'pass.json').write_text(json.dumps(dict(engine=digest('engine_k.py'),file=digest(R/'confirmation.csv'),script=digest('confirm_k.py'),passed=True),indent=2)+'\n')
def confirm():
 verified()
 data=json.loads((R/'pass.json').read_text())
 assert data['passed'] and data['file']==digest(R/'confirmation.csv') and data['script']==digest('confirm_k.py')
if __name__=='__main__':run()
