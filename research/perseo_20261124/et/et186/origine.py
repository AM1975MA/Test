"""ET186. Calendari locali, filtri di ET185, etichette a cinque aperture. Dalla radice estratta."""
import sys,os
from pathlib import Path
for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):os.environ[k]='1'
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'et185'))
import motore as e
from motore import *
from campioni import campiona,banda
D=ROOT/'et186';O=D/'out';T=ROOT/'tmp186'
for dest in (O,T):dest.mkdir(exist_ok=True)
R=np.arange(301);TRN=np.array(TRAIN);VAL=np.array(VALID)
POL=['DIN','SECONDO_VG','SECONDO_G','V_G','SECONDO','M','PIANI','W','FERMO','RISCHIO','OCCASIONE','E14','E14_M','E14_W','UNICA','UNICA_M','UNICA_W','R3']
CID=POL.index
LABELS=['rischio','coppia','esterno']
def save6(df,f):
 df.to_csv(O/f,index=False,float_format='%.13g',compression={'method':'gzip','mtime':0} if str(f).endswith('.gz') else None)
def weight(p,primario):
 # Stessi filtri e stessa rappresentazione numerica di ET185
 def decide(side):
  u,h,j,l=[np.where(side>0,p[:,:,i],p[:,:,i+1]) for i in [12,16,14,18]]
  a=side*(u>h);a=np.where((j>2*l)&(j>u),a*1.5,a)
  return np.where(a==1,2/3,np.where(a==-1,1/3,.5+a/6))
 v=p[:,:,11];on=np.isfinite(v)
 return np.stack((decide(np.where(v>0,-1.,0.)),decide(-on.astype(float)),decide(np.where(on,-np.sign(v),0.)),np.broadcast_to(np.where(primario,1/3,.5),v.shape)),1)
def input185(m):
 mi=M.index(m)
 p=np.empty((301,market(m).test.sum(),20));w=np.empty(p.shape[:2]);c=np.empty((301,18,4,75))
 for step in ['train','valid']:
  z=np.load(TMP/f'segnali_{step}.npz');ix=z['r']
  b=np.load(TMP/f'coppie_{step}.npz')['x'];take=b[0,:,11]==mi
  assert np.all(b[:,take,11]==mi)
  p[ix]=z['pred'][:,take];w[ix]=z['w'][:,DINAM.index('DIN')][:,take]
  c[ix]=np.load(TMP/f'conti_{step}.npz')['y'][:,mi]
 return np.concatenate([w[:,None],weight(p,market(m).stamp[market(m).test]>=START)],1),c
def targets(t,w):
 u=NS(**vars(t));u.info=t.info.copy();u.info[t.z.test,1]=w
 return run(u,'E0000',cap=False,shock=False,output=True)
def trade(t,ids,w,base='DIN',sc='base',audit=False):
 z=t.z;q=z.q; q['risk_mode'][:]=t.mode
 return z.book.run(ids,np.ascontiguousarray(w),z.fixed if base=='UNICA' else q['dist'],z.nocap if base=='DIN' else q['g'],sc,True,base!='DIN',details=audit)
def timers(z):
 days=z.days;wk=days.to_period('W-SUN')
 ks=np.arange(z.start,z.n-1);ks=ks[(wk[ks]!=wk[ks-1])|np.isin(ks,z.ix)]
 ix=np.searchsorted(z.ix,ks,side='right')-1
 plan=ks==z.ix[ix];monthly=plan&(z.stamp[ix]!=z.stamp[ix-1])
 dates=days[ks];months=dates.to_period('M').asi8
 post=months>=START
 assert monthly[post].sum()==34 and plan[post].sum()==(43 if z.m=='TR' else 34)
 last=np.maximum.accumulate(np.where(plan,np.arange(len(ks)),-1))
 assert np.all(last[post]>=0) and np.array_equal(ks[last[post]],z.ix[ix[post]])
 # Prossimo piano usato nelle sole etichette a posteriori.
 nxt=np.r_[z.ix,z.n-1][ix+1]
 ev=pd.DataFrame(dict(lettura=dates.strftime('%Y-%m-%d'),chiusura=days[ks-1].strftime('%Y-%m-%d'),pianoAttivo=days[z.ix[ix]].strftime('%Y-%m-%d'),k=ks,clock=months,piano=plan,mensile=monthly,extra=~plan,ultimo=last,primario=post,prossimo=nxt,termine=ks+5,osservabile=ks+5<z.n))
 return ks,ix,ev
def external(z,ix):
 m=z.m
 fs=sorted((F/'project/u76/results'/m).glob('CANDIDATI_*.csv.gz'))
 rank=pd.concat([pd.read_csv(x) for x in fs]);assert ((rank.known<rank.date)&(rank.score_date<rank.date)).all()
 if m=='EU':
  b=pd.read_csv(F.parent/'results/calendar_eu.csv.gz')
  assert (b.last_local_session<b.date).all()
  rank=pd.concat([b,rank[~rank.date.isin(b.date)]],ignore_index=True)
 names=pd.Index(z.q['tickers'][:-2]);fm=pd.read_csv(W/f'families_{m}.csv').set_index('ticker').loc[names].family.to_numpy()
 mask=np.vstack((np.ones((1,len(names)),bool),np.load(W/f'mask_{m}.npy')))
 filt=rank[rank.eligible & rank['rank'].notna() & rank.ticker.isin(names)]
 ranks0={tag:d.sort_values(['rank','ticker']) for tag,d in filt.groupby(filt.date.str[:7])}
 hist=np.load(W/f'prices_{m}.npz')['close'][-z.n:]
 fc=load_fc().query('market==@m')
 eligible={tag:set(g[g.ok].ticker) for tag,g in fc.groupby(fc.date.str[:7])}
 p=choices(m,'NO_CLUSTER')[0];third=np.full(p.shape[:2],-1,int)
 for k in np.unique(ix):
  date=z.days[z.ix[k]];d=ranks0[date.strftime('%Y-%m')]
  assert d.date.max()<=str(date.date())
  tag=date.strftime('%Y-%m')
  if tag in eligible:
   assert fc.loc[fc.date.str.startswith(tag),'date'].max()<=str(date.date())
   d=d[d.ticker.isin(eligible[tag])]
  else:
   assert tag=='2021-12'
   k0=z.ix[k];h=hist[k0-127:k0]
   ok=np.isfinite(h[-1])&(np.isfinite(np.diff(h,axis=0)).sum(0)>=100)
   d=d[d.ticker.isin(names[ok])]
  pool0=names.get_indexer(d.ticker);a,b=p[:,k,:2].astype(int).T
  good=mask[:,pool0]&(fm[pool0]!=fm[a,None])&(fm[pool0]!=fm[b,None])
  assert good.any(1).all()
  third[:,k]=pool0[good.argmax(1)]
 assert np.all(mask[R[:,None],third[:,ix]])
 return third[:,ix]
def precompute(m):
 z=market(m);mi=M.index(m);q=z.q;ks,ix,ev=timers(z);third=external(z,ix)
 w,c=input185(m);p=np.empty((301,len(ks),3),int)
 nav=np.empty((301,z.n))
 for r in R:
  t=path(m,r,'NO_CLUSTER');ids,u=targets(t,w[r,0]);p[r,:,:2]=ids[ks];p[r,:,2]=third[r]
  res=trade(t,ids,u);nav[r]=res['nav']
  np.testing.assert_array_equal(metrics(t,res,False),c[r,NOMI.index('DIN'),0])
 assert (p<z.cash).all() and (p>=0).all()
 # Ogni serie usa i prezzi fino alla chiusura precedente. Nessun riempimento di un prezzo mancante nel calcolo dei segnali.
 raw=np.load(W/f'prices_{m}.npz')['close'][-z.n:]
 frame=pd.DataFrame(np.log(np.where((raw>0)&q['low_observed'][:,:z.cash],raw,np.nan)))
 result=[]
 for col in [frame.diff(5),frame.diff(21),frame.diff(63),frame.diff().rolling(21,min_periods=18).std(),frame-frame.rolling(21,min_periods=18).max()]:
  result.append(col.to_numpy()[ks-1])
 full=np.stack(result,-1);bm=full[:,list(q['tickers']).index(q['bm'].item())]
 a=full[np.arange(len(ks))[None,:,None],p];avg=(a[:,:,0]+a[:,:,1])/2
 common=np.broadcast_to(bm[None,:,:],avg.shape)
 X=np.concatenate([avg,abs(a[:,:,0]-a[:,:,1]),common],-1)
 U=np.concatenate([a,a-avg[:,:,None,:],np.broadcast_to(common[:,:,None,:],a.shape)],-1)
 # Solo per le etichette future.
 end=ks+5;Y=np.full((301,len(ks),4),np.nan);earliest=np.zeros((301,len(ks)),int)
 fwd=ks[:,None]+np.arange(1,6);fwd=fwd.clip(max=z.n-1)
 low=nav[:,fwd]/nav[:,ks,None]-1
 Y[:,:,0]=low.min(2)<=-.03;earliest[:]=np.where(Y[:,:,0]==1,(low<=-.03).argmax(2)+1,0)
 h=end.clip(max=z.n-1);j=ks[None,:,None];h=h[None,:,None]
 rr=q['O'][h,p]/q['O'][j,p]-1
 rr[~(q['observed'][h,p]&q['observed'][j,p])]=np.nan
 for i in range(3):
  target=rr[:,:,i];ref=rr[:,:,1-i] if i<2 else rr[:,:,:2].mean(2)
  Y[:,:,i+1]=np.where(np.isfinite(target+ref),(target>0)&(target-ref>=.03),np.nan)
 rr[:,end>=z.n]=np.nan;Y[:,end>=z.n]=np.nan;earliest[:,end>=z.n]=0
 assert (ev.chiusura<ev.lettura).all() and (ev.pianoAttivo<=ev.lettura).all()
 ev.insert(0,'area',m)
 np.savez(T/f'input_{m}.npz',X=X,U=U,Y=Y,id=p,earliest=earliest,w=w,ks=ks,returns=rr)
 save6(ev,f'calendario_{m}.csv')
 print(m,'date',len(ks),'verifica',ev[ev.primario][['mensile','piano','extra']].sum().tolist(),flush=True)
if __name__=='__main__':
 setup()
 for m in M:precompute(m)
