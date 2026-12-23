from inventario import *
import pickle,time,warnings,hashlib,itertools
sys.path.insert(0,'eq12')
import scelta as sc,fattori as fa
from scipy.stats import rankdata
from bars import metadata
from types import SimpleNamespace as NS
from functools import lru_cache
tag=sys.argv[1]
folder=T/tag;folder.mkdir(exist_ok=True)
@lru_cache(None)
def panels(m):
 return carica(m,base=tag=='B') if tag in ('Q','B') else dict(np.load(T/('TR2.npz' if tag=='G' and m=='TR' else m+'.npz')))
def one(m):
 src=Path('m5/build.py').read_text();src=src[src.index('START=pd.Timestamp'):src.index('if __name__')]
 src=src[:src.index('plan=pd.read_csv')]+"plan=plans[m]"+src[src.index(';plan_dates=plan.index'):]
 src=src[:src.index('    with np.load')]+"""    if True:
        raw=panels(m)
"""+src[src.index('        dates=pd.DatetimeIndex'):]
 src=src.replace('for h in [21]:','for h in H:').replace('            training.append','            if h==21:training.append')
 env=dict(globals(),plans=sc.plans);exec(src,env)
 return env['extract'](m,pd.Timestamp('2026-11-02'))
sc.arrays=panels
sc.plans,sc.ranks=sc.parentsC()
def fit():
 if tag=='B':
  import multiprocessing as mp
  with mp.get_context('fork').Pool(3) as pool:obj=pool.map(one,sc.M)
 else:obj=[one(m) for m in sc.M]
 for i,n in [(0,'statistics'),(1,'evaluation'),(2,'coverage'),(3,'calendar')]:
  f=pd.concat([o[i] for o in obj],ignore_index=True);f.to_pickle(folder/(n+'_full.pkl'))
  if i==2:f.to_csv(folder/'copertura.csv',index=False)
 for o in obj:
  assert (o[0].date<o[0].maturity).all()
 local=[(o[0][o[0].h==21],*o[1:]) for o in obj]
 e,l=fa.stima(obj=local);l.to_csv(folder/'parametri.csv',index=False)
 s=Path('tmp16/m4.py').read_text()
 env=dict(globals(),OUT=folder)
 exec(s[s.index('START=pd.Timestamp'):s.index('def verify')]+s[s.index('def fits('):s.index('def with_labels')],env)
 r,t,b=env['fits']('full')
 assert (b.last_maturity<b.month+'-01').all()
 K=env['K'];cols=env['ARMS'];assert len(cols)==96
 e=e.sort_values(K).reset_index(drop=True);assert e[K].equals(r[K]) and r[K].equals(t[K])
 good=r[cols].notna()&t[cols].notna()
 e['active']=good.all(axis=1)
 e['n_conf']=good.sum(axis=1)
 for k,v in [('ridge_raw',r),('top_raw',t)]:
  assert np.allclose(e[k][e[k].notna()],v.D_H21_M6_R12[e[k].notna()],atol=1.e-10)
  e[k]=v.D_H21_M6_R12
 cov=e.groupby(['market','date']).agg(n=('ticker','size'),conf=('n_conf','min')).reset_index()
 cov.to_csv(R/('configurazioni_'+tag+'.csv'),index=False)
 print(cov[cov.date.isin(pd.to_datetime(['2025-09-03','2026-07-02']))],flush=True)
 e.to_pickle(folder/'fattori')
if not (folder/'fattori').exists():fit()
e=pd.read_pickle(folder/'fattori')
if not (folder/'fit').exists():
 # Stessa ponderazione di M6, con allineamento vettoriale di piano e mese.
 s=Path('m6.py').read_text()
 s=s[s.index('def calc_path'):s.index('def choose(')]
 s=s.replace('np.array([counts.loc[(mo,m)]*mk.loc[mo] for mo,m in zip(train.month,train.market)])','(counts.reindex(pd.MultiIndex.from_frame(train[["month","market"]])).to_numpy()*train.month.map(mk).to_numpy())')
 def px(m,cut):
  a=panels(m);return pd.DataFrame(a['open'],index=pd.DatetimeIndex(a['dates']),columns=a['names']).loc[:cut]
 env=dict(globals(),MARKETS=sc.M,plan=lambda m:sc.plans[m],parents=lambda cut:e[e.date<=cut],prices=px,LAMBDA=1/12,END=pd.Timestamp('2026-11-02'))
 exec(fa.src('m6.py','RF=','ARMS=')+s,env)
 q,*_=env['build'](pd.Timestamp('2026-11-02'))
 pred,l=env['fit'](q);assert (l.max_maturity<l.month+'-01').all();l.to_csv(folder/'m6.csv',index=False)
 pred.to_pickle(folder/'fit')
pred=pd.read_pickle(folder/'fit')
ss={m:sc.selezione(m) for m in sc.M}
a=pd.concat([sc.proposals(s,pred) for s in ss.values()],ignore_index=True)
a=a[a.replica.isin(np.load('tmp12/panieri_id.npy'))].copy()
sc.proposte=sc.calibrate(a);sc.proposte.to_csv(folder/'proposte.csv',index=False)
print(sc.proposte.query("market=='TR' and replica==0 and date in ['2025-09-03','2026-07-02']").to_string(index=False),flush=True)
sc.ss={'TR':sc.selezione('TR')};sc.B=folder
print(tag,sc.completa('TR'),flush=True)
