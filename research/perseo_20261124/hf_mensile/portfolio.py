"""Path-dependent simulated decisions, using the Perseo T03 / C01 implementation."""
from setup_data import *
import conto as c
import portafoglio as t3
import time, json
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache

@lru_cache(maxsize=1)
def control(m):
 return c.controls(m)

def run(job):
 m,arm=job
 tick=time.time()
 s=pd.read_pickle('tmp/score_'+arm+'.pkl').query('market==@m').copy()
 s['e01']=s.r01;s['e01_gross']=s.r01_gross
 t3.controlla(s)
 dest=Path(f'tmp/{m}_{arm}')
 dest.mkdir(exist_ok=True)
 stamp=hashlib.sha256(s.to_csv(index=False).encode()).hexdigest()
 if (dest/'ok').exists() and (dest/'ok').read_text()==stamp:return
 ctrl=control(m)
 h=c.History(ctrl,s,trail=False)
 ref=pd.read_pickle(f'tmp/base_{m}_metriche.pkl').query('arm=="UNICA" and scenario=="base" and period=="main"').cagr.item()
 bags=[];base=None
 for sc in c.CASES:
  r=c.replay('R01',sc,s,history=h)
  assert r['trail_changes']==0 and len(r['decisions'])==len(h.opportunities)
  if not r['decisions'].action.ne(0).any():c.verify_control(m,'UNICA',sc,h.pk,h.ref,r)
  bags.append(c.ledger(m,arm,sc,r,h))
  if sc=='base':base=r
 for k in bags[0]:
  pd.concat([r[k] for r in bags],ignore_index=True).to_pickle(dest/(k+'.pkl'))
 print(m,arm,'paths OK',int(base['decisions'].action.ne(0).sum()),round(time.time()-tick,1),flush=True)
 t3.ARMI={arm:'R01'}
 # Fixed cuts on which forecasts after the cutoff are changed. All earlier transactions must agree.
 t3.TAGLI=('2024-06-14','2025-06-30',*[str(d.date()) for d in h.days[(h.days.year>=2022)&~h.days.year.duplicated()]])
 t3.prefissi(ctrl,m,s,{arm:base}).to_pickle(dest/'prefissi.pkl')
 t3.omissioni(m,h,s,{arm:base},ref).to_pickle(dest/'omissioni.pkl')
 (dest/'ok').write_text(stamp)
 print(m,arm,'omissions OK',round(time.time()-tick,1),flush=True)

if __name__=='__main__':
 assert len(pd.read_csv('results/parita.csv'))==36
 arms=sys.argv[1:] or json.loads(Path('tmp/arms.json').read_text())
 jobs=[(m,a) for a in arms for m in M]
 with ProcessPoolExecutor(int(os.environ.get('WORKERS','5'))) as pool:
  list(pool.map(run,jobs))
