"""ET188. Ricette originali e ricalcolo separato dei segnali sui singoli conti."""
from pathlib import Path
import sys
ROOT8=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT8/'et187'))
from isolati import *
from prevedi import predict7
from previsioni import reg
from cross import combine
from functools import lru_cache
import zstandard as zstd
H=root/'et188';OUT8=H/'out';TEMP=root/'tmp188'
for f8 in [TEMP,OUT8]:f8.mkdir(parents=True,exist_ok=True)
names='UNICA F7 E14 E0013 E0414 E0414+C A00 A10 B10 S00 S10 S11 R2 R3 DIN DIRETTO'.split()
modes='base R O X P N RP ON C CN R+ON P+O P+ON N+O N+ON O_7 P_7 PO_7 O_nat P_nat PO_nat'.split()
schema=json.loads((root/'et184/out/schema.json').read_text())
rcp={**schema['models'],**json.loads((root/'et184/out/ricomposte.json').read_text())}
recipes={k:Recipe(**rcp[k if k not in DINAM else 'R3']) for k in names}
types=['D','NO_CLUSTER','BOTH']
assert set(a.typ for a in recipes.values())==set(types)
L=len(names);K=len(modes)
def save(d,f):
 d.to_csv(OUT8/f,index=False,float_format='%.13g',compression={'method':'gzip','mtime':0} if str(f).endswith('.gz') else None)
@lru_cache(None)
def sig():
 a={};b={}
 for st in ('train','valid'):
  w=np.load(TMP/f'segnali_{st}.npz');p=np.load(root/f'et184/dati/segnali_{st}.npz')
  assert np.array_equal(w['r'],p['r'])
  for r,u,v in zip(p['r'],p['y'],w['w']):
   a[r]=dict(zip(schema['pred'],u));b[r]=v
 return a,b
def goals(m,r):
 a,b=sig();paths={s:path(m,r,s) for s in types}
 for key in names:
  rec=recipes[key];t=paths[rec.typ];z=t.z
  y=a[r][t.typ]
  if key in DINAM:
   w=b[r][DINAM.index(key),y[:,11]==M.index(m)]
   ids,x=targets(t,w)
  else:ids,x=apply(t,y,rec,output=True)
  assert ids.dtype==np.int64 and x.dtype==float and rec.reentry
  yield key,t,ids,x
def inputs(z,t,key):
 q=z.q;q['risk_mode'][:]=t.mode;rec=recipes[key]
 dist=q['dist'] if rec.brake else z.fixed
 cap=q['g7'] if key=='F7' else q['g'] if rec.cap else z.nocap
 return dist,cap,rec.shock
def calendar(m):
 ev=dates7(m);dt=pd.DatetimeIndex(ev.lettura);mo=dt.to_period('M')
 return ((mo==pd.DatetimeIndex(ev.pianoAttivo).to_period('M'))&(mo==(dt+pd.Timedelta(days=7)).to_period('M'))&ev.primario.to_numpy())
def features8(z,ks,id2):
 q=z.q
 raw=np.load(W/f'prices_{z.m}.npz')['close'][-z.n:]
 frame=pd.DataFrame(np.log(np.where((raw>0)&q['low_observed'][:,:z.cash],raw,np.nan)))
 result=[]
 for col in [frame.diff(5),frame.diff(21),frame.diff(63),frame.diff().rolling(21,min_periods=18).std(),frame-frame.rolling(21,min_periods=18).max()]:
  result.append(col.to_numpy()[ks-1])
 full=np.stack(result,-1);bm=full[:,list(q['tickers']).index(q['bm'].item())]
 a=full[np.arange(len(ks))[None,:,None],id2];avg=(a[:,:,0]+a[:,:,1])/2
 common=np.broadcast_to(bm[None,:,:],avg.shape)
 X=np.concatenate([avg,abs(a[:,:,0]-a[:,:,1]),common],-1)
 U=np.concatenate([a,a-avg[:,:,None,:],np.broadcast_to(common[:,:,None,:],a.shape)],-1)
 j=ks[None,:,None];h=np.minimum(j+5,z.n-1)
 rr=q['O'][h,id2]/q['O'][j,id2]-1
 rr[~(q['observed'][h,id2]&q['observed'][j,id2])]=np.nan
 rr[:,ks+5>=z.n]=np.nan
 y=np.where(np.isfinite(rr.sum(2,keepdims=True)),(rr>0)&(rr-rr[:,:,::-1]>=.03),np.nan)
 return X,U,y
def native(m):
 z=market(m);ks,pi,ev=timers(z);ex=np.flatnonzero(ev.extra);mon=ev.clock.to_numpy()
 assert np.array_equal(ks[ex],dates7(m).k.to_numpy())
 old=np.load(T/f'input_{m}.npz')
 ids=np.stack([[path(m,r,s).ids[pi] for r in R] for s in types])
 assert ids.min()>=0 and ids.max()<z.cash
 np.testing.assert_array_equal(ids[1],old['id'][:,:,:2])
 ret=np.empty((L,301,len(ks),2))
 valid=np.load(TMP/'conti_valid.npz')['y'][:,M.index(m)]
 fwd=(ks[:,None]+np.arange(1,6)).clip(max=z.n-1)
 for r in R:
  for i,(k,t,ab,w) in enumerate(goals(m,r)):
   dist,cap,shock=inputs(z,t,k)
   b=z.book.run(ab,w,dist,cap,'base',True,shock)
   if r in IR and k in NOMI:np.testing.assert_array_equal(metrics(t,b,False),valid[list(IR).index(r),NOMI.index(k),0])
   n=b['nav'];d=n[fwd]/n[ks,None]-1
   ret[i,r]=np.c_[d.min(1),d[:,-1]]
 ret[:,:,ks+5>=z.n]=np.nan
 print(m,'conti di origine verificati',flush=True)
 weeks=ks[ex];grant=calendar(m);logs=[]
 pred=np.full((L,301,len(ex),2),np.nan);thr=np.full((L,len(ex),2),np.nan)
 op=np.full((3,301,len(ex),2),np.nan);cut=np.full((3,len(ex)),np.nan);real=op.copy()
 for j,s in enumerate(types):
  X,U,Y=features8(z,ks,ids[j])
  if j==1:
   np.testing.assert_array_equal(X,old['X']);np.testing.assert_array_equal(Y,old['Y'][:,:,1:3])
  real[j]=Y[:,ex];xx=X[:,ex]
  for mo in range(START,START+34):
   first=np.flatnonzero(z.days.to_period('M').asi8==mo)[0];take=ks+5<first;te=mon[ex]==mo
   assert take.any() and te.any() and ks[take].max()+5<first<=weeks[te].min()
   lab=np.broadcast_to(ks[take][None,:,None],(len(TRN),take.sum(),2))
   yh,q,h,n,l=reg(U[TRN][:,take],Y[TRN][:,take],lab,U[:,ex[te]],True)
   op[j][:,te]=yh;cut[j,te]=h
   logs.append([m,s,'O',z.days[first].date(),z.days[ks[take].max()+5].date(),n,l,q,h])
   for i,k in enumerate(names):
    if recipes[k].typ!=s:continue
    y=ret[i];alarm=np.where(np.isfinite(y[:,:,0]),y[:,:,0]<=-.03,np.nan)
    yh,q,h,n,l=reg(X[TRN][:,take],alarm[TRN][:,take],lab[:,:,0],X[:,ex[te]],False)
    pred[i][:,te,0]=yh;thr[i,te,0]=h
    logs.append([m,k,'R',z.days[first].date(),z.days[ks[take].max()+5].date(),n,l,q,h])
    pers=np.where(y[:,ex,0]<=-.03,(y[:,ex,1]<=-.03).astype(float),np.nan)
    yh,q,n,l,fit,beta=predict7(xx,pers,weeks,take[ex],te,True)
    assert not fit[IR].any()
    pred[i][:,te,1]=yh;thr[i,te,1]=q
    logs.append([m,k,'P',z.days[first].date(),z.days[weeks[fit.any(0)].max()+5].date(),n,l,q,q])
 side=np.where((op.max(3)>cut[:,None])&(op[:,:,:,0]!=op[:,:,:,1]),op.argmax(3)+1,0)
 alarm=(pred>thr[:,None]).all(3)
 zero=np.load(WORK/f'pred_{m}.npz')['flag']
 np.testing.assert_array_equal(alarm[names.index('DIN')],zero[:,ID('P')]<0)
 np.testing.assert_array_equal(side[1],zero[:,ID('O')])
 np.savez_compressed(TEMP/f'segnali_{m}.npz',names=names,types=types,op=op,cut=cut,side=side.astype('i1'),pred=pred,thr=thr,alarm=alarm,ret=ret[:,:,ex],real=real,grant=grant,k=weeks,ids=ids[:,:,ex].astype('i2'))
 print(m,'parità avvisi DIN',flush=True)
 return logs
if __name__=='__main__':
 combine();setup()
 log=[]
 for m in ['TR','USA','EU']:log.extend(native(m))
 save(pd.DataFrame(log,columns='area modello segnale primoGiorno ultimoEsito righe date media soglia'.split()),'stime.csv.gz')
