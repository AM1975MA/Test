from setup_data import *
import conto as c
from concurrent.futures import ProcessPoolExecutor
def run(m):
 ctrl=c.controls(m)
 score=c.load_scores().query('market==@m')
 h=c.History(ctrl,score,trail=False)
 checks=[]; logs=[]
 for sc in c.CASES:
  for a in c.CONTROL:
   pk,u=ctrl[0][a]
   r=c.run_native(pk,u,sc)
   checks.append(dict(c.verify_control(m,a,sc,pk,u,r),kind='control'))
   logs.append(c.ledger(m,a,sc,r,h))
   if a=='UNICA':
    alt=c.replay('R01',sc,score,history=h,omit=h.opportunities,verbose=False)
    assert alt['trail_changes']==0
    checks.append(dict(c.verify_control(m,a,sc,h.pk,h.ref,alt),kind='fallback'))
  print(m,sc,'parity OK',flush=True)
 for name in logs[0]:
  pd.concat([r[name] for r in logs],ignore_index=True).to_pickle(f'tmp/base_{m}_{name}.pkl')
 return checks
if __name__=='__main__':
 with ProcessPoolExecutor(2) as pool:
  pd.DataFrame(sum(pool.map(run,M),[])).to_csv('results/parita.csv',index=False)
