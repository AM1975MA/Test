"""Post-hoc sensitivity. Revalue outcomes and execution on Q1 D2, keeping all forecasts fixed."""
from setup_data import *
import tempfile,json
import conto as c
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0,str(Q/'prova'))
import rettifiche as d2
from evaluate import save
import ranking

def run(m):
 arms=json.loads(Path('tmp/arms.json').read_text())
 ref=pd.read_csv(Q/'prova/out/e_metriche.csv',float_precision='round_trip').query("market==@m and arm in ['UNICA','F7']")
 before=c.src.R
 with tempfile.TemporaryDirectory(dir='tmp') as td:
  folder=Path(td).resolve()
  for f in ('inputs','plans','macro.csv','project'):(folder/f).symlink_to(before/f)
  (folder/'corrette').mkdir()
  a=d2.carica(m)
  np.savez(folder/'corrette'/f'{m}.npz',**a)
  try:
   c.src.R=folder
   ctrl=c.controls(m)
   frames=[]
   for arm in ['UNICA','F7']+arms:
    s=pd.read_pickle('tmp/score_'+(arm if arm in arms else 'T2')+'.pkl').query('market==@m').copy()
    s['e01']=s.r01;s['e01_gross']=s.r01_gross
    stamp=hashlib.sha256(s.to_csv(index=False).encode()).hexdigest()
    p=Path('tmp/d2_'+m+'_'+arm+'.pkl')
    if p.exists() and pd.read_pickle(p)[0]==stamp:
     frames.append(pd.read_pickle(p)[1]);continue
    h=c.History(ctrl,s,trail=False)
    mm=[]
    for sc in c.CASES:
     if arm in c.CONTROL:r=c.run_native(*ctrl[0][arm],sc)
     else:r=c.replay('R01',sc,s,history=h)
     g=c.ledger(m,arm,sc,r,h)
     assert g['riconciliazione'].max_nav.max()<1e-7
     mm.append(g['metriche'])
    df=pd.concat(mm,ignore_index=True);pd.to_pickle((stamp,df),p);frames.append(df)
    print(m,arm,'ok',flush=True)
   stats=pd.concat(frames,ignore_index=True)
   match=stats.merge(ref,on=['market','arm','scenario','period'],validate='1:1')
   assert len(match)==24
   for f in ['cagr','maxdd','final','orders','fees']:
    assert abs(match[f+'_x']-match[f+'_y']).max()<1.e-7
  finally:c.src.R=before
 z=pd.read_pickle('tmp/stock.pkl').query('market==@m')
 scores=pd.read_pickle('tmp/scores.pkl').query('market==@m')
 dates=pd.DatetimeIndex(a['dates']); names=pd.Index(a['names'])
 records=[]
 for dt,g in z.groupby('date'):
  if pd.isna(g.end.iloc[0]):continue
  i,j=dates.get_indexer([dt,g.end.iloc[0]]); t=names.get_indexer(g.ticker)
  assert min(i,j,t.min())>=0
  if not all(np.all(np.isfinite(v)&(v>0)) for v in [a[k][r,t] for r in (i,j) for k in ('open','volume')]):continue
  y=pd.Series(a['open'][j,t]/a['open'][i,t]-1,index=g.ticker)
  top=g[g.in10].set_index('ticker')
  key=scores[scores.date.eq(dt)].copy()
  for arm in arms:
   key['net']=key[arm]-key.cost
   _,sel=ranking.choose(key,'net')
   r=key.loc[key.action.eq(sel)].iloc[0]
   u=r.weight*(y[r.challenger]-y[r.old])-r.cost if sel else 0.
   ret=y.loc[top.index]
   records.append(dict(market=m,date=dt,arm=arm,ic=top[arm].rank().corr(ret.rank()),orig=top.orig_score.rank().corr(ret.rank()),
     choice=u,mse=np.nan if arm.startswith('R01') else ((top[arm]-ret)**2).mean(),zero=(ret**2).mean(),local=((top.local-ret)**2).mean()))
 f=pd.DataFrame(records)
 assert len(f)==dict(USA=57,EU=58,TR=53)[m]*len(arms)
 return stats,f
if __name__=='__main__':
 with ProcessPoolExecutor(3) as pool:
  frames=list(pool.map(run,M))
 metrics,pred=[pd.concat(d,ignore_index=True) for d in zip(*frames)]
 save(metrics,'d2_metriche')
 save(pred,'d2_esiti')
 save(pred.groupby(['market','arm']).agg(n=('ic','size'),ic=('ic','mean'),orig=('orig','mean'),choice=('choice','mean'),mse=('mse','mean'),zero=('zero','mean'),local=('local','mean')).reset_index(),'d2_sintesi',False)
