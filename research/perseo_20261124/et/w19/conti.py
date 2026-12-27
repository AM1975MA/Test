"""W19. Backtest annidato, scorciatoie solo su oggetti che si ripetono."""
from piani import *
from math import floor
from zipfile import ZipFile
from io import BytesIO
from scipy.stats import rankdata
from types import SimpleNamespace
B=root/'W10'
rc=json.load(open('et184/out/schema.json'))['models']|json.load(open('et184/out/ricomposte.json'))
s=(B/'conto_test.py').read_text()
exec(s[s.index('def check'):s.index('def verifica')])
s=(B/'selezione.py').read_text()
exec('def locale(m,z,ix,pairs):\n q=z.q;n=z.n;c=z.cash\n lr,l,mom,offset=raw[m]\n pesi.offset=offset;pesi.l=l;pesi.mom=mom\n'+s[s.index(' day=np.arange(ix[0]'):s.index('def storici')])
s=inspect.getsource(conto.simula)
s=s[:s.index('    if np.shape(dist)')]+s[s.index('    cash=10000.'):]

env=dict(conto.__dict__);exec(s,env);sim=env['simula']
class Dist:
 def __init__(self,m,br):self.val=conto.carica(m)['dist'];self.br=br
 def __getitem__(self,k):
  h,j=k
  if np.ndim(h):return np.where(self.br[h],self.val[h,j],.055)
  return self.val[h,j] if self.br[h] else .055
keys=[k[:-4] for k in np.load(B/'TR_obiettivi.npz').files if k.endswith('_ids')]
assert len(keys)==13 and keys[0]=='R10_UNICA'
def grid(m):
 q=conto.carica(m).copy();q['risk_mode']=q['risk_mode'].astype(np.uint8)
 return q
model.loadq=grid
def pre(m):
 z=model.market(m);q=z.q
 conto.griglia(m,m=='TR')
 with np.load(sel.F/'corrette'/f'{m}.npz') as raw:
  assert np.array_equal(raw['names'],q['tickers'][:-2])
  offset=pd.DatetimeIndex(raw['dates']).get_loc(z.days[0])
  l=np.log(raw['close']);o=np.log(raw['open'])
 return np.diff(l,axis=0,prepend=np.nan),l,np.clip(o[1:]-l[:-1],-.1,.1)+np.clip(l[1:]-o[1:],-.1,.1),offset
def getlib(m,p,pred,control=False):
 z=model.market(m);q=z.q;n=z.n
 ix=p['I'];pairs=p['six' if control else 'pair']
 lib={k:g for k,g,_,_ in locale(m,z,ix,pairs)}
 for label in ('UNICA','E0013','E0414','S11'):
  rec=Recipe(**rc[label]);t=model.path(m,0,rec.typ)
  pr=pred
  if control and label=='S11':
   dat=pred[:,:12].copy();sel0=dat[:,11]==M.index(m)
   hold=dat.copy()
   # Predizione sul controllo con fit ottenuto sui dati della strategia.
   x=model.features(t);pr=pred.copy()
   for k in range(pd.Period('2024-01','M').ordinal,pd.Period('2026-11','M').ordinal,3):
    part=hold.copy();test=(dat[:,9]>=k)&(dat[:,9]<k+3)
    part[sel0&test,:6]=x[test[sel0]]
    part[part[:,10]>=k,6:9]=np.nan
    part[part[:,9]>=k+3,:9]=np.nan
    pr[test,12:]=model.from_pairs(part)[test,12:]
  ids,w=apply(t,pr,rec,output=True)
  lib['H_'+label]=(ids,w,t.mode,np.full(n,rec.brake),q['g'] if rec.cap else z.nocap,np.full(n,rec.shock))
 assert list(lib)==keys
 return [np.stack(v) for v in zip(*lib.values())]
def choice(nav,months):
 # È impossibile consultare il futuro del conto interno in questa funzione.
 assert nav.shape==(13,months[-1]+1) and len(months)>=19 and (nav[:,0]==10000).all()
 log=np.log(nav[:,-1]/10000)
 dd=(1-nav/np.maximum.accumulate(nav,axis=1)).max(1)
 g=log-np.maximum(0,np.log1p(-dd[0])-np.log1p(-dd))
 r=np.diff(np.log(nav[:,months[::-6][::-1]]),axis=1)
 mid=np.median(r,axis=1);sta=mid-np.median(abs(r-mid[:,None]),axis=1)
 def win(x):return np.flatnonzero(x>=x.max()-1.e-12)[0]
 cand=np.flatnonzero(sta>=sta.max()-1.e-12)
 return [win(g),win(log),cand[win(g[cand])],win(g[:9])],np.stack([log,dd,g,sta])
def ensemble(lib,cash):
 ids,w,mode,br,cap,shock=lib
 n=ids.shape[1];r=np.arange(n)
 v=np.zeros((n,cash+2))
 np.add.at(v,(r[None,:,None],ids),w/13.)
 v[:,cash:]=0.
 total=v.sum(1)
 ix=np.empty((n,2),int);wt=np.zeros((n,2))
 for j in (0,1):
  a=v.argmax(1);wt[:,j]=v[r,a];ix[:,j]=np.where(wt[:,j]>0,a,cash);v[r,a]=-1
 wt*= (total/np.where(total>0,wt.sum(1),1.))[:,None]
 np.testing.assert_allclose(wt.sum(1),total,atol=1.e-12)
 return ix,wt,(mode.sum(0)>=7).astype(np.uint8),br.sum(0)>=7,np.median(cap,0),shock.sum(0)>=7
def run(m,plan,st,en):
 ids,w,mode,br,cap,shock=plan
 dist=Dist(m,br)
 return sim(m,ids,w,mode,dist,cap,st,en,shock=shock,intere=1,slip=10)[:2]
def back(group,tag,m,pp,pred,supply):
 z=model.market(m);n=z.n;d=z.days;mo=np.flatnonzero(~d.to_period('M').duplicated())
 st,en=mo[48],mo[82];init=mo[27];cuts=mo[47:81];test=mo[48:82]
 assert np.all(cuts<test-5) and en==n-1
 keep=U[f'{group}_{m}_{tag}'];allowed=np.r_[keep,True,True]
 model.choices=supply
 lib=getlib(m,pp[m],pred)
 assert allowed[lib[0][:,init:en]].all()
 checkbase=tag=='B'
 if checkbase:orig=np.load(R/group/(m+'_conti.npz'))
 out={};prefix=0
 internal=[]
 for j,key in enumerate(keys):
  plan=[x[j] for x in lib];v,o=run(m,plan,init,cuts[-1])
  assert keep[o['id']].all() and (o['day']<cuts[-1]).all()
  if checkbase:
   np.testing.assert_array_equal(v,orig['interno_'+key],err_msg=m+group+key)
   np.testing.assert_array_equal(o,orig['ordini_'+key])
  if checkbase or (j==(int(cuts[0])+len(tag))%13):
   c=cuts[17 if checkbase else 0];u,f=run(m,plan,init,c)
   np.testing.assert_array_equal(v[:len(u)],u);np.testing.assert_array_equal(o[o['day']<c],f)
   prefix+=1
  internal.append(v)
 internal=np.array(internal)
 ch=[];scores=[]
 for i,c in enumerate(cuts):
  w,t=choice(internal[:,:c-init+1],mo[27:48+i]-init)
  ch.append(w);scores.append(t)
 ch=np.array(ch).T
 out['ch']=ch;out['scores']=np.array(scores)
 out['cuts']=cuts;out['mo']=mo[48:]-st
 if checkbase:
  orig.close()
  fixed=ch
 else:
  with np.load(W/'ris'/group/(m+'_B.npz')) as base:fixed=base['ch']
 ind=np.clip(test.searchsorted(np.arange(n),'right')-1,0,33)
 def blend(x,ll=lib):return [a[x[ind],np.arange(n)] for a in ll]
 plans={k:[a[j] for a in lib] for j,k in enumerate(keys)}
 plans.update({k:blend(ch[j]) for j,k in enumerate(['G','L','S','G9'])})
 plans['C']=ensemble(lib,z.cash)
 def cn(m,typ):return pp[m]['M'],pp[m]['M_mode']
 model.choices=cn
 bench=getlib(m,pp[m],pred,True)
 plans['M']=blend(ch[0],bench)
 if not checkbase:
  for j,k in enumerate(['G','L','S','G9']):plans[k+'0']=blend(fixed[j])
  plans['M0']=blend(fixed[0],bench)
 years=(d[en]-d[st]).days/365.2425
 if checkbase:orig=np.load(R/group/(m+'_conti.npz'))
 rows=[]
 for k,plan in plans.items():
  ids,w,mode,br,cap,shock=plan
  assert allowed[ids[st:en]].all()
  v,o=run(m,plan,st,en)
  assert keep[o['id']].all() and len(v)==en-st+1
  er,cash=check(m,st,en,v,o,Dist(m,br),1,0,15,10,0,m=='TR')
  if checkbase and k in ('G','L','M'):
   np.testing.assert_array_equal(v,orig[k],err_msg=m+group+k)
   np.testing.assert_array_equal(o,orig[k+'_ord'])
  if (checkbase and k in ['G','R10_UNICA','S','C','M','L','G9']) or k=='G':
   c=test[17];u,f=run(m,plan,st,c)
   np.testing.assert_array_equal(v[:len(u)],u);np.testing.assert_array_equal(o[o['day']<c],f)
   prefix+=1
  rr=v[1:]/v[:-1]-1;dd=(v/np.maximum.accumulate(v)-1).min()
  vs=v[mo[[48,60,72,82]]-st]
  rows.append([group,m,tag,k,100*((v[-1]/10000)**(1/years)-1),v[-1],100*dd,np.sqrt(252)*rr.mean()/rr.std(ddof=1),len(o),o['stop'].sum(),o['fee'].sum(),er,cash,*list(100*(vs[1:]/vs[:-1]-1))])
  out[k]=v;out[k+'_ord']=o
 if checkbase:orig.close()
 out['prefix']=prefix
 # Obiettivi dei tredici conti prima dei vincoli di esecuzione.
 for field,x in zip(['ids','w','mode','br','cap','shock'],lib):out['target_'+field]=x
 path=W/'ris'/group/(m+'_'+tag)
 np.savez_compressed(path,**out)
 return rows
def job(jobid):
 group,tag=jobid
 now=time.time();dire=W/'ris'/group;dire.mkdir(parents=True,exist_ok=True)
 dest=dire/(tag+'.csv')
 if dest.exists():return
 pp={}
 for m in M:
  path=W/'piani'/group/(m+'_'+tag+'.npz')
  with np.load(path) as a:pp[m]={k:a[k] for k in a.files}
 def supply(m,typ):return pp[m][typ],pp[m][typ+'_mode']
 model.choices=supply
 pred=model.train(('NO_CLUSTER',0))
 if tag=='B':np.testing.assert_allclose(pred,np.load(R/group/'s11.npy'),atol=1e-10,rtol=0)
 np.save(dire/('s11_'+tag+'.npy'),pred)
 rows=[]
 for m in M:rows.extend(back(group,tag,m,pp,pred,supply))
 table=pd.DataFrame(rows,columns='gruppo area scenario metodo CAGR saldo maxDD Sharpe ordini stop costi erroreNAV cassaMin anno24 anno25 anno26'.split())
 tmp=dest.with_suffix('.tmp');table.to_csv(tmp,index=False,float_format='%.14g');tmp.replace(dest)
 print(group,tag,round(time.time()-now,3),flush=True)
if __name__=='__main__':
 raw={m:pre(m) for m in M}
 print('pronto',flush=True)
 job(('FULL','B'))
 job(('FULL','X123'))
 with mp.get_context('fork').Pool(int(os.getenv('JOBS',7))) as pool:
  for t in tags:
   list(pool.imap_unordered(job,[(g,t) for g in groups]))

