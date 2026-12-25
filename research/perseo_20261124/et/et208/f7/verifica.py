"""Eseguire da workf7, dopo ricalcola.sh. Legge soltanto cache generate localmente."""
import sys,pickle
sys.path.insert(0,'eq12')
from scelta import *
import scelta as sc
D=Path('../et208/f7')
zz=np.load(D/'coppie.npz');ids=zz['r']
eq=np.testing.assert_array_equal
log=[]
for tag in 'AC':
 B=T/tag
 for market in M:
  for typ in ['D','NO_CLUSTER']:
   filename=f'plans_{market}_{typ}.npz'
   a=np.load(B/filename);b=np.load(Path('../esecuzione')/tag/filename)
   for k in ['ix','plan','mode']:eq(a[k],b[k])
   log.append([tag,market,typ+'_replica',len(a['ix']),301,0])
 # Ricostruzione esplicita di TR senza F7, comprese conferme e riserve
 sc.plans,sc.ranks=pickle.load(open(B/'selezioni','rb'))
 sc.ss={m:sc.selezione(m) for m in M}
 sc.B=T/(tag+'_pre');sc.B.mkdir(exist_ok=True)
 sc.proposte=pd.read_csv(B/'proposte.csv',parse_dates=['date','end','last_maturity'])
 sc.proposte['month']=sc.proposte.date.dt.to_period('M')
 pr=sc.proposte
 assert (pr.last_maturity.isna()|(pr.last_maturity<pr.month.dt.start_time)).all()
 assert (pr.date<pr.end).all()
 sc.proposte=pr[pr.passed==False].copy()
 sc.completa('TR')
 pre=np.load(sc.B/'plans_TR_D.npz')
 valid=pre['plan'][0,:,0]!=1848
 preplan=pre['plan'][ids][:,valid]
 eq(pre['ix'][valid],zz[tag+'_ix']);eq(preplan[:,:,:2],zz[tag+'_pre']);eq(preplan[:,:,3:5],zz[tag+'_pre_info'])
 log.append([tag,'TR','pre_senza_F7',valid.sum(),91,0])
 # Confronto progressivo con archivio troncato a ogni mese di proposta:
 # le righe non maturate non sono presenti nel campione della calibrazione.
 for mo,rows in pr[pr.replica.isin(ids)&(pr.market=='TR')].groupby('month'):
  past=pr.loc[(pr.end<mo.start_time)&pr.net.notna()&pr.replica.isin(ids)].copy()
  assert past.empty or (past.date<mo.start_time).all()
  by=past.groupby('replica').agg(nn=('net','size'),mm=('month','nunique'),bb=('bias','mean'),ww=('win','sum'))
  local=past[past.market=='TR'].groupby('replica').agg(ll=('net','size'),bl=('bias','mean'),wl=('win','sum'))
  u=rows.join(by,on='replica').join(local,on='replica')
  yes=(u.mm>=12)&(u.ll>=8)
  mean=(u.pred+(u.bb+u.bl)*.5).where(yes)
  prob=(.5*((1+u.ww)/(2+u.nn)+(1+u.wl)/(2+u.ll))).where(yes)
  for col,v in [('mean',mean),('prob',prob)]:np.testing.assert_allclose(u[col],v,rtol=0,atol=1e-12,equal_nan=True)
  eq(yes&(mean>0)&(prob>.5),u.passed)
 log.append([tag,'TR','calibrazioni_troncate',len(pr[pr.replica.isin(ids)&(pr.market=='TR')]),91,0])
 # Verifica di fine serie. Nessun prezzo del futuro necessario per emettere
 # l'eventuale proposta all'ultimo piano. Segnaposto oltre la fine dei dati.
 pl={m:s.iloc[[-1]].copy() for m,s in sc.plans.items()}
 for m,x in pl.items():
  if x.index[0]>=pd.Timestamp('2026-11-02'):continue
  x.loc[pd.Timestamp('2026-11-03')]=x.iloc[-1]
 ev=pd.read_pickle(T/'fattori')
 raw=pd.read_pickle(B/'fit')
 tail,_=sc.coppie(pl,ev,'2026-11-02')
 if len(tail):
  assert tail.y.isna().all() and tail.dd.isna().all()
  env=dict(globals(),LAMBDA=1/12)
  exec(src('m6.py','RF=','ARMS=')+src('m6.py','def fit(','def choose'),env)
  f,_=env['fit'](pd.concat([raw,tail]).sort_values(['market','date','a','b']).reset_index(drop=True))
  pp=calibrate(pd.concat([proposals(s,f) for s in sc.ss.values()],ignore_index=True))
  last=sc.plans['TR'].index[-1]
  last_p=pp[(pp.market=='TR')&(pp.date==last)]
  for label,valids in [('proposte',last_p),('calibrate_accettate',last_p[last_p.passed])]:
   log.append([tag,'TR','terminale_'+label,len(valids[valids.replica.isin(ids)]),91,0])
  sc.proposte=last_p
  sc.B=T/(tag+'_term');sc.B.mkdir(exist_ok=True)
  if last_p.passed.any():
   sc.completa('TR')
   t=np.load(sc.B/'plans_TR_D.npz')['plan'][ids,-1]
   log.append([tag,'TR','terminale_cambi',int(t[:,6].sum()),91,int(t[-1,6])])
  else:log.append([tag,'TR','terminale_cambi',0,91,0])
 else:log.append([tag,'TR','terminale_inammissibile',0,91,0])
 print(log,flush=True)
pd.DataFrame(log,columns='ramo area verifica n panieri scarti_o_cambio_terminale_catalogo'.split()).to_csv(D/'verifica.csv',index=False)
