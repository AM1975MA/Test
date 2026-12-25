"""ET208. Controfattuale di F7, a calendario e regole di ammissibilità fissi."""
from pathlib import Path
import numpy as np,pandas as pd,hashlib,zipfile,io
from functools import lru_cache
D=Path('et208/f7')
arc=Path('inputs208/ETF/Perseo_EQ14.zip')
inputs=set()
def get(path):
 inputs.add(Path(path))
 return np.load(path,allow_pickle=False)
def eq14(name):
 inputs.add(arc)
 with zipfile.ZipFile(arc) as f:return np.load(io.BytesIO(f.read('tmp12/'+name)),allow_pickle=False)
def read(path):
 inputs.add(Path(path));return pd.read_csv(path)
eq=np.testing.assert_array_equal
q=get('tmp12/prices_TR.npz');days=pd.DatetimeIndex(q['dates']);cat=pd.Index(q['tickers'][:-2]);n=len(cat)
masks=get('esecuzione/C/segnali.npz')['masks']
ids=get('esecuzione/C/piani.npz')['r']
eq(ids,get('esecuzione/A/piani.npz')['r'])
eq(masks,np.vstack([np.ones(n,bool),get('et182/disegno/mask_TR.npy')])[ids])
assert len(ids)==91 and ids[-1]==0 and len(set(ids))==91
p=get('inputs/Perseo_F29/frozen/corrette/TR.npz');dd=pd.DatetimeIndex(p['dates']);op=p['open'];eq(p['names'],cat)
res=dict(r=ids);actions=[];audit=[];summary=[]
for tag in 'AC':
 z=get(f'esecuzione/{tag}/plans_TR_D.npz')
 v=z['plan'];valid=v[0,:,0]!=n;ix=z['ix'][valid]
 assert len(ix)==dict(A=82,C=105)[tag] and (np.diff(ix)>0).all()
 plan=v[:,valid];after=plan[:,:,:2].astype(int);used=plan[:,:,6].astype(bool)
 dates=days[ix];monthly=~dates.to_period('M').duplicated();assert monthly.sum()==82
 stamp=read(f'esecuzione/{tag}/date_TR.csv')[valid]
 eq(pd.to_datetime(stamp.date),dates)
 assert (stamp.known<stamp.date).all()
 eq(pd.to_datetime(stamp.known),days[ix-1])
 if tag=='A':
  orig=eq14('autoTR.npz')['AP']
  f=read('eq12/A/fonti.csv').query("area=='TR'")
  eq(f.piano,stamp.date);assert (f.segnale<f.piano).all() and (f.noto<f.piano).all()
 else:
  f=read('inputs/Perseo_F29/frozen/m5/plan_TR.csv').dropna(subset=['a'])
  eq(f.date,stamp.date);eq(f.known,stamp.known)
  orig=np.stack([cat.get_indexer(f[k]) for k in ('a','b')],axis=-1)
  ref=eq14('rep14/plans_TR_D.npz')
  for key in ('ix','plan','mode'):eq(z[key],ref[key])
 assert orig.shape==(len(ix),2) and orig.min()>=0 and orig.max()<n
 # ET182 richiede che entrambe le gambe originarie siano disponibili e
 # che la coppia pre-F7 coincida in ordine con quella d'origine.
 before=np.where(used[:,:,None],orig,after)
 eq((before==orig).all(-1),plan[:,:,5].astype(bool))
 assert ((before!=after).sum(-1)==used).all()
 eq(before[0],orig)
 if tag=='C':
  base=eq14('prima/plans_TR_D.npz')
  eq(base['ix'],ix);eq(base['plan'][:,:,:2],before)
 pre,post,changed=before[ids],after[ids],used[ids]
 postinfo=plan[ids,:,3:5].copy()
 if tag=='C':
  preinfo=base['plan'][ids,:,3:5].copy()
 else:
  assert not changed[-1].any()
  preinfo=postinfo.copy()
  # Le sostituzioni in A riguardano date con graduatoria U19. L'origine è
  # la medesima coppia del catalogo, che non applica F7 in queste date.
  with zipfile.ZipFile(arc) as f:
   scores=pd.read_csv(f.open('tmp12/u19.csv.gz'),compression='gzip',parse_dates=['signal_date']).query("market=='TR'")
  family=read('inputs/Perseo_F29/frozen/project/u64/results/CATALOGO_TR.csv').set_index('isin').loc[cat].family.fillna(pd.Series(cat,index=cat)).values
  cl=p['close']
  for h in np.where(changed.any(0))[0]:
   day=dates[h];k=dd.get_loc(day)
   sig=scores.signal_date[scores.signal_date<day].max()
   assert (day-sig).days<=7
   ok=np.isfinite(cl[k-1])&(np.isfinite(np.diff(np.log(cl[k-127:k]),axis=0)).sum(0)>=100)
   v=scores[scores.signal_date==sig].set_index('ticker').score.reindex(cat).where(ok).dropna().sort_values(ascending=False,kind='stable')
   order=cat.get_indexer(v.index)
   x,y=orig[h]
   past=np.diff(np.log(cl[k-64:k,[x,y]]),axis=0);past=past[np.isfinite(past).all(1)]
   rho=np.corrcoef(past.T)[0,1] if len(past)>=45 else np.nan
   for j in np.flatnonzero(changed[:,h]):
    top=set(pd.unique(family[order[masks[j,order]]])[:10])
    preinfo[j,h]=[postinfo[-1,h,0],rho>=.80 and not(family[x] in top and family[y] in top)]
 eq(preinfo[~changed],postinfo[~changed])
 res[tag+'_pre_info']=preinfo
 res[tag+'_post_info']=postinfo
 # I nomi conservano l'ordine per isolare il cambio di una sola gamba.
 for m in (pre,post):
  assert (m[:,:,0]!=m[:,:,1]).all() and masks[np.arange(len(ids))[:,None,None],m].all()
 res.update({tag+'_ix':ix,tag+'_pre':pre,tag+'_post':post,tag+'_eventi':changed,tag+'_mensile':monthly})
 # Direzione locale prima delle difese, rendimenti rettificati apertura-apertura,
 # pesi uguali e nessun costo. Solo sugli eventi cambiati.
 elapsed=dd.get_indexer(dates);end=np.r_[elapsed[1:],dd.get_loc(days[-1])]
 for j,h in zip(*np.where(changed)):
  lhs=pre[j,h];rhs=post[j,h];t=np.nonzero(lhs!=rhs)[0].item()
  px=lambda a:op[end[h],a]/op[elapsed[h],a]-1
  actions.append([tag,j,ids[j],str(dates[h].date()),str(dd[end[h]].date()),int(monthly[h]),t+1,*cat[lhs],*cat[rhs],px(lhs[t]),px(rhs[t]),(px(rhs[t])-px(lhs[t]))/2])
 for label,sl in [('mensili',monthly),('revisioni',~monthly),('insieme',np.ones(len(ix),bool))]:
  if sl.any():
   summary.append([tag,label,int(sl.sum()),int(changed[-1,sl].sum()),int(changed[:-1,sl].sum()),int(changed[:-1,sl].any(1).sum()),int(changed[:-1,sl].any(0).sum()),int(used[:,sl].sum())])
 log=read(f'eq12/{tag}/m6.csv')
 assert (log.max_maturity<log.month+'-01').all()
 audit.append([tag,'M6',len(log),log.month.min(),log.month.max(),log.max_maturity.max(),(pd.to_datetime(log.month+'-01')-pd.to_datetime(log.max_maturity)).dt.days.min()])
log=read('eq12/m45.csv')
assert (log.maturazione<log.mese+'-01').all()
audit.append(['A,C','M4/M5',len(log),log.mese.min(),log.mese.max(),log.maturazione.max(),(pd.to_datetime(log.mese+'-01')-pd.to_datetime(log.maturazione)).dt.days.min()])
np.savez_compressed(D/'coppie.npz',**res)
a=pd.DataFrame(actions,columns='ramo indice maschera data fine mensile gamba prima1 prima2 dopo1 dopo2 r_uscente r_entrante delta_coppia'.split())
a.to_csv(D/'azioni.csv',index=False)
s=pd.DataFrame(summary,columns='ramo tipo piani cambi_catalogo cambi_90 panieri_attivi_90 date_attive_90 cambi_301'.split())
s.to_csv(D/'sintesi.csv',index=False)
pd.DataFrame(audit,columns='ramo modello stime primo ultimo maturazione_max giorni_min_prima_del_mese'.split()).to_csv(D/'cronologia.csv',index=False)
(D/'fonti.sha256').write_text(''.join(f'{hashlib.sha256(f.read_bytes()).hexdigest()}  {f}\n' for f in sorted(inputs)))
print(s.to_string(index=False),a[a.maschera==0].to_string(index=False),sep='\n')
