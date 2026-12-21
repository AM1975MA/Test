"""Genera i tre indici dalla ricostruzione congelata ET182, prima di qualunque aggregazione."""
from pathlib import Path
import sys,os
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'et182'))
from finish import *
import dataclasses,hashlib
U=root/'et183';work=root/'tmp183';dest=U/'out'
def definitions():
 old=json.loads((OUT/'ricette.json').read_text())
 defs={k:Recipe(**old[k]) for k in ['UNICA','F7','E14','E0414','E0414+C']}
 for w,rule,shock in [('A','E0244',True),('B','E0444',True),('D','E0344',True),('S','E0344',False)]:
  for f7 in [0,1]:
   for c in [0,1]:
    defs[f'{w}{f7}{c}']=Recipe(rule,typ='NO_CLUSTER' if f7 else 'BOTH',pol='C' if c else 'REF',cap=False,shock=shock)
 assert defs['A00']==Recipe(**old['EXTRA']) and defs['B10']==Recipe(**old['MAIN'])
 assert defs['D00']==Recipe(**old['MAX900']) and defs['S10']==Recipe(**json.loads((OUT/'post.json').read_text())['spec'])
 return defs
def one(r):
 vals=[]; log=[]
 for m in M:
  paths={t:path(m,r,t) for t in ('D','NO_CLUSTER','BOTH')}
  pred={t:predcache(t,r) for t in paths}
  for label,rec in recs.items():
   t=paths[rec.typ];z=t.z
   for sc in scenarios:
    x=apply(t,pred[rec.typ],rec,sc)
    vals.append(x['nav'][position[m]])
    log.append([r,label,m,sc,*metr(t,x)])
 return np.stack(vals).reshape(3,len(recs),len(scenarios),-1),log
def main(raw=False):
 global recs,position,scenarios
 setup();loadpred('train','valid')
 recs=definitions();scenarios=SC[:1] if raw else SC
 if raw:
  from stress import rebuild
  rebuild()
 days=[market(m).days[market(m).start:] for m in M]
 idx=days[0].intersection(days[1]).intersection(days[2])
 assert idx.size==1196
 position={m:market(m).days.get_indexer(idx) for m in M}
 assert all(min(i)>=0 for i in position.values())
 fx=pd.read_csv(U/'eurusd.csv',parse_dates=['date'])
 assert hashlib.sha256((U/'eurusd.csv').read_bytes()).hexdigest()=='7f0d9e7a660a3feec345ee0d3cca02cc1f6863d24e0a50cfa5091e4c987ce4fc'
 assert fx.date.is_monotonic_increasing and fx.date.is_unique and fx.usd_per_eur.between(.6,1.8).all()
 v=fx.iloc[fx.date.searchsorted(idx,side='left')-1]
 gaps=(idx-pd.DatetimeIndex(v.date)).days
 assert min(gaps)>0 and max(gaps)<=7
 first=np.flatnonzero(~idx.to_period('M').duplicated())
 assert (pd.to_datetime(pd.read_csv(OUT/'calendario.csv').comune)==idx[first]).all()
 if not raw:
  pd.DataFrame({'date':idx,'fx_date':v.date.values,'usd_per_eur':v.usd_per_eur.values,'days_lag':gaps}).to_csv(U/'griglia_cambio.csv',index=False)
  (dest/'regole.json').write_text(json.dumps({k:asdict(v) for k,v in recs.items()},indent=2)+'\n')
  print('FX',len(fx),min(gaps),max(gaps),v.iloc[0].to_dict(),v.iloc[-1].to_dict(),flush=True)
 for m in M:
  for t in ['NO_CLUSTER','BOTH']:choices(m,t)
 logs=[]; prefix='senza' if raw else 'nav'
 arr={k:np.lib.format.open_memmap(work/f'{prefix}_{k}.npy',mode='w+',dtype=np.float64,shape=(len(scenarios),300,3,len(idx))) for k in recs}
 with mp.get_context('fork').Pool(7) as ex:
  for n,(x,lg) in enumerate(ex.imap(one,range(1,301))):
   assert (x>0).all() and np.isfinite(x).all()
   logs.extend(lg)
   for j,k in enumerate(recs):arr[k][:,n]=x[:,j].transpose(1,0,2)
   if (n+1)%50==0:print(prefix,n+1,flush=True)
 for a in arr.values():a.flush()
 df=pd.DataFrame(logs,columns=['r','regola','market','scenario',*MET])
 df.to_csv(U/f'{prefix}_locali.csv.gz',index=False,float_format='%.14g',compression={'method':'gzip','mtime':0})
 if raw:return
 prior=pd.concat([pd.read_csv(OUT/q) for q in ['conti.csv.gz','post_conti.csv.gz','pareggio.csv.gz']],ignore_index=True)
 prior=prior[prior.r>0]
 keys={'A00':'EXTRA','A10':'E0244_F7','B10':'MAIN','D00':'MAX900','S10':'POST',**{n:n for n in list(recs)[:5]}}
 d=df[df.regola.isin(keys)].copy()
 d['name']=d.regola.map(keys)
 a=d.merge(prior,on=['r','market','scenario','name'],suffixes=('','_orig'),validate='1:1')
 assert len(a)==36000
 for k in ['cagr','dd','stops','orders']:
  a[k]=abs(a[k]-a[k+'_orig'])
  assert a[k].max()<1.e-10
 a.groupby('regola').agg(conti=('r','size'),errCAGR=('cagr','max'),errDD=('dd','max'),errStop=('stops','max'),errOrdini=('orders','max')).to_csv(dest/'parita_locale.csv')
 for k,n in [('A00','EXTRA'),('B10','MAIN'),('D00','MAX900'),('S10','POST'),('UNICA','UNICA')]:
  for j,m in enumerate(M):
   if k=='S10':a=np.load(OUT/f'nav_{m}_POST.npz');x=a['nav']
   else:a=np.load(OUT/f'nav_{m}.npz');x=a['nav'][:,list(a['strategies']).index(n)]
   np.testing.assert_array_equal(x[:,pd.DatetimeIndex(a['days']).get_indexer(idx)],arr[k][0,:,j,:])
 print('OK 36000',flush=True)
if __name__=='__main__':main('raw' in sys.argv)
