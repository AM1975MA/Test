"""EQ16, verifica complementare. Usa soltanto decisioni già emesse e dati disponibili prima degli ordini."""
from pathlib import Path
import numpy as np,pandas as pd,sys
R=Path('eq16v')
sys.path.insert(0,'eq12')
from mercati import mercato
if not Path('tmp12/prices_TR.npz').exists():mercato('TR')
q=np.load('tmp12/prices_TR.npz');days=pd.DatetimeIndex(q['dates']);cat=pd.Index(q['tickers'])
ix=np.load('esecuzione/C/segnali.npz')['plans']
eq=np.testing.assert_array_equal
eq(ix,np.load('tmp12/test_CM.npz')['ix'])
ids=np.load('esecuzione/C/piani.npz')['r']
eq(ids,np.load('esecuzione/A/piani.npz')['r'])
masks=np.load('esecuzione/C/segnali.npz')['masks']
pred=pd.read_csv('eq19b/date.csv').query("metodo=='R149'").sort_values('esecuzione')
eq(pd.to_datetime(pred.esecuzione),days[ix]);assert pred.disponibile.all()
assert (pred[['ultimo_segnale','ultima_seduta_USA','ultima_seduta_TR','ultima_comune']].max(axis=1)<pred.formazione).all() and (pred.formazione<pred.esecuzione).all()
f=pd.read_csv('eq12/A/fonti.csv').query("area=='TR'")
assert (f.noto<f.piano).all() and (f.segnale<f.piano).all()
a=np.load('esecuzione/A/plans_TR_NO_CLUSTER.npz')
eq(pd.to_datetime(f.piano),days[a['ix']]);assert np.all(a['ix']<=ix)
ap=a['plan'][ids];A=ap[:,:,:2].astype(int)
eq(np.sort(A),np.sort(np.load('tmp12/AM.npz')['ids'][:,1][:,ix]))
source=dict(np.load('tmp19/pairs.npz'))
pairs={k:source[k] for k in ['U109','HL','R149']}
base=np.load('tmp12/prima/plans_TR_NO_CLUSTER.npz')
eq(base['plan'][ids][:,base['ix'].searchsorted(ix),:2].astype(int),pairs['U109'])
# HL è il primo e il secondo ETF ammissibile nella graduatoria locale U76.
local=pd.concat(pd.read_csv(p) for p in Path('inputs/Perseo_F29/frozen/project/u76/results/TR').glob('CANDIDATI_*.csv.gz'))
local=local[local.ticker.isin(cat[:1848])&local.eligible&local['rank'].notna()&(local.date<'2026-11-02')].copy()
assert (local[['score_date','known']].max(axis=1)<local.date).all() and local[['score_date','known']].notna().all().all()
for h,(day,g) in enumerate(local.groupby('date')):
 assert day==pred.formazione.iloc[h] and day<pred.esecuzione.iloc[h]
 ll=cat.get_indexer(g.sort_values(['rank','ticker']).ticker);assert min(ll)>=0
 eq(np.stack([ll[mask[ll]][:2] for mask in masks]),pairs['HL'][:,h])
pairs['A']=A
def make(eqv,backup):
 chosen=set(eqv)
 for k in backup:
  if len(chosen)==2:break
  chosen.add(int(k))
 return sorted(chosen,key=lambda j:cat[j])+[1848]*(2-len(chosen))
details=pd.read_csv('tmp19/dettaglio.csv.gz').query("metodo=='R149'").sort_values(['j','mese'])
assert len(details)==7462 and not details.duplicated(['j','mese']).any()
cover=np.zeros((91,82),int)
for k in ['RA','RC','Aord','HLord']:pairs[k]=np.zeros_like(A)
for rec in details.itertuples():
 j=rec.j;h=pd.Period(rec.mese).ordinal-pd.Period('2020-01').ordinal
 assert ids[j]==rec.paniere and days[ix[h]].strftime('%Y-%m')==rec.mese and rec.pronto
 e=[cat.get_loc(u) for u in [rec.eq1,rec.eq2] if pd.notna(u)]
 cover[j,h]=len(set(e));assert cover[j,h]==rec.n
 for k,back in [('R149',pairs['HL'][j,h]),('RA',A[j,h]),('RC',[])]:
  val=make(e,back);assert val==make(e[::-1],back)
  if k=='R149':eq(val,pairs[k][j,h])
  else:pairs[k][j,h]=val
 for k in ['HL','A']:pairs[k+'ord'][j,h]=make([],pairs[k][j,h])
for k,arr in pairs.items():
 assert arr.shape==(91,82,2) and arr.min()>=0 and arr.max()<=1848
 assert ((arr[:,:,0]!=arr[:,:,1])|(arr[:,:,0]==1848)).all()
 assert ((arr==1848)|masks[np.arange(91)[:,None,None],np.minimum(1847,arr)]).all()
for k in ['RC','RA']:eq(pairs[k][cover==2],pairs['R149'][cover==2])
eq(pairs['RA'][cover==0],pairs['Aord'][cover==0])
eq((pairs['RC']<1848).sum(2),cover)
# Sensibilità successiva alla prima lettura. R76 conserva i 74 simboli comuni.
d76=pd.read_csv('tmp19/dettaglio.csv.gz').query("metodo=='R76'").sort_values(['j','mese'])
eq(d76[['j','mese']].values,details[['j','mese']].values)
p76=pd.read_csv('eq19b/date.csv').query("metodo=='R76'").sort_values('esecuzione')
assert (p76.ultimo_segnale<p76.formazione).all();eq(p76.esecuzione.values,pred.esecuzione.values)
pairs['R76']=source['R76'];pairs['RA76']=np.empty_like(A);c76=np.zeros_like(cover)
for rec in d76.itertuples():
 j=rec.j;h=pd.Period(rec.mese).ordinal-pd.Period('2020-01').ordinal
 e=[cat.get_loc(u) for u in [rec.eq1,rec.eq2] if pd.notna(u)]
 c76[j,h]=len(set(e));eq(make(e,pairs['HL'][j,h]),pairs['R76'][j,h])
 pairs['RA76'][j,h]=make(e,A[j,h])
both=(c76==2)&(cover==2)
for k,z in [('comune149','RA'),('comune76','RA76')]:
 pairs[k]=np.where(both[:,:,None],pairs[z],pairs['Aord'])
pairs['solo2']=np.where((cover==2)[:,:,None],pairs['RA'],pairs['Aord'])
pairs['solo1']=np.where((cover==1)[:,:,None],pairs['RA'],pairs['Aord'])
# Se mancano entrambi gli equivalenti resta la stessa coppia autonoma.
for lab,arr in pairs.items():
 assert ((arr==1848)|masks[np.arange(91)[:,None,None],np.minimum(1847,arr)]).all()
 assert ((arr[:,:,0]!=arr[:,:,1])|(arr[:,:,0]==1848)).all()
np.save(R/'copertura76.npy',c76)
np.savez_compressed(R/'coppie.npz',**pairs,copertura=cover)
print('Piani con F7 in A',int(ap[:,:,6].sum()),int(ap[-1,:,6].sum()),'copertura',np.bincount(cover[-1]),flush=True)
# Motore EQ19B senza cambiare la funzione di esecuzione. Rimuove la scrittura del registro prezzi.
env={'__name__':'conti'}
exec(Path('eq19b/runbook.py').read_text(),env)
code=env['engine']()
code=code[:code.index("    if version!='EQ14':")]+code[code.index('  mo=pd.DataFrame'):]
saved=dict(np.load('tmp19/conto_mesi.npz'))
rets={};monthly=[]
ctx=dict(version='EQ17',barfile='conto_TR/barre.npz',pairs=pairs,monthly19=monthly,returns=rets,cols_key=env['cols_key'])
exec(code,ctx)
res=pd.DataFrame(ctx['run']('C'))
for k in ['U109','HL','R149','R76']:np.testing.assert_allclose(rets[k],saved[k],rtol=0,atol=1e-10)
old=pd.read_csv('eq19/conto.csv.gz').query("versione=='EQ17' and strategia in ['U109','HL','R149','R76']").set_index(env['cols_key']).sort_index()
new=res.set_index(env['cols_key']).loc[old.index]
for k in ['ordini','finale','dd','cagr','costi']:np.testing.assert_allclose(old[k],new[k],rtol=1e-11,atol=1e-9)
print('Replica',len(new),'ordini',res.ordini.sum(),'errore',res.errore.max())
res.to_csv(R/'conti.csv',index=False)
np.savez_compressed(R/'rendimenti.npz',**rets)
pd.concat(monthly).to_csv(R/'saldi.csv.gz',index=False)
