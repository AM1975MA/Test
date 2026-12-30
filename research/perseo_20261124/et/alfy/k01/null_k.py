from engine_k import *
from scipy.stats import ttest_1samp
def run():
 assert '17 passed' in (R/'replica.txt').read_text()
 assert all(digest(J/l[66:])==l[:64] for l in (J/'SHA256.txt').read_text().splitlines())
 assert not json.loads((J/'results/gate01J.json').read_text())['allow_02']
 stats0=[];samples=[]
 for h in [5,21]:
  rng=np.random.default_rng([42,11,h]);runs=[]
  for chunk in range(16):
   n=24;t=np.arange(60)*h+64
   path=(1+rng.normal(0,.01,(n,t[-1]+h+2,60))).cumprod(1)
   def signals(nav):
    return nav[:,t]/nav[:,t-21]-1,nav[:,t]/nav[:,t-63]-1
   y,m=signals(path)
   r=path[:,t+1+h]/path[:,t+1]-1
   assert np.all(t[:-1]+1+h==t[1:]+1)
   a=path.copy();a[:,t[15]+1:]*=1.3
   for orig,new in zip([y,m],signals(a)):np.testing.assert_array_equal(orig[:,:16],new[:,:16])
   # Ten equal synthetic groups, liquidity order inside each group known at t.
   cs=y.reshape(n,len(t),10,6).mean(3)
   cr=(ranked(cs)[:,:,:,None]+np.arange(6)*10).reshape(y.shape)
   g=np.repeat(np.arange(10),6)
   for j in [0,20,59]:
    np.testing.assert_array_equal(cr[0,j],hier(y[0,j],g,61-np.arange(60),np.arange(60))[0])
   ranks=np.stack([ranked(y),ranked(m),cr],axis=2)
   old=np.zeros((n,3,60),bool);young=old.copy()
   mask=np.empty((n,len(t),6,60),bool)
   for j in range(len(t)):
    old,young=stable(ranks[:,j],old,young)
    mask[:,j,::2]=ranks[:,j]<=10;mask[:,j,1::2]=old
   assert (mask.sum(-1)==10).all()
   perf=(mask*r[:,:,None,:]).sum(-1)/10
   sharpe=perf.mean(1)/perf.std(1,ddof=1)*np.sqrt(252/h)
   yr=ranked(-r)-30.5
   # Spearman of actual binary selection (average ties) with future return.
   ic=((mask-1/6)*yr[:,:,None,:]).sum(-1)/(np.linalg.norm(yr,axis=-1)[:,:,None]*np.sqrt(10*5/6))
   assert np.mean((ranked(r)<=10)*r)>0
   runs.append(np.stack([ic.mean(1),sharpe],axis=-1))
  b=np.concatenate(runs)
  for j,k in enumerate(methods):
   for f,var in enumerate(['rank_ic','gross_sharpe']):
    x=b[:,j,f];tst,p=ttest_1samp(x,0.)
    stats0.append([h,k,var,len(x),x.mean(),tst,p])
    samples.append(pd.DataFrame(dict(H=h,method=k,stat=var,trial=np.arange(len(x)),value=x)))
 out=pd.DataFrame(stats0,columns='H method stat paths mean t p'.split())
 out['holm']=holm(out.p);out.to_csv(R/'random.csv',index=False)
 pd.concat(samples,ignore_index=True).to_parquet(P/'random.parquet',index=False)
 print(out.nsmallest(3,'p').to_string(index=False),flush=True)
 assert out.holm.min()>.05
 (R/'preflight.json').write_text(json.dumps(dict(ok=True,engine=digest('engine_k.py'),null=digest(R/'random.csv'),parent=digest(J/'SHA256.txt')),indent=2)+'\n')
if __name__=='__main__':run()
