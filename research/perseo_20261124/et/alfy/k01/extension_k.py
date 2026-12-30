from common_k import *
from confirm_k import confirm
import sys,exchange_calendars as ec
from scipy.cluster.hierarchy import linkage,fcluster
from scipy.spatial.distance import squareform
sys.path[:0]=['..','../f01']
from src.universe import winners
from src.features import features,transforms,roll
from models import learn
CUT=pd.Timestamp('2026-11-02')
END=pd.Timestamp('2026-12-29')
def archive(m):
 return np.load(ROOT/'cache/rebuild'/f'{"USA" if m=="USA" else "EU"}_daily.npz')
def read_bar(path,sym,d,us):
 obj=json.loads(path.read_bytes())['chart']['result'][0]
 meta=obj['meta'];tz='America/New_York' if us else 'Europe/Berlin'
 def dates(t):return pd.to_datetime(t,unit='s',utc=True).tz_convert(tz).tz_localize(None).normalize()
 u=pd.DataFrame(obj['indicators']['quote'][0],index=dates(obj['timestamp']))
 if u.index.has_duplicates or u.index.max()>END:return None,'dates'
 if meta['currency']!=('USD' if us else 'EUR') or meta.get('instrumentType')!='ETF' or not us and meta.get('exchangeName')!='GER':return None,'identity'
 if meta['symbol'].upper()!=sym.upper() or meta['exchangeTimezoneName']!=tz:return None,'market'
 if not u.index[u.index>CUT].isin(d).all():return None,'calendar'
 u=u.reindex(d)
 u['div']=0.;u['split']=False
 for kind,v in obj.get('events',{}).items():
  if not v:continue
  if kind not in ['splits','dividends','capitalGains']:return None,'event'
  for e in v.values():
   t=dates([e['date']])[0]
   if t<=CUT:continue
   if t not in d:return None,'off_event'
   if kind=='splits':u.loc[t,'split']=True
   else:u.loc[t,'div']+=float(e['amount'])
 return u,'ok'
def extend(m):
 confirm();us=m=='USA'
 src=archive(m);a=pd.read_parquet(P/'cohort.parquet')
 a=a[a.market==m].sort_values('asset').reset_index(drop=True)
 ids=pd.Index(a.asset);ix=pd.Index(src['names']).get_indexer(ids)
 assert ix.min()>=0 and ids.is_unique and a.symbol.is_unique
 old=pd.DatetimeIndex(src['dates'])
 d=ec.get_calendar('XNYS' if us else 'XETR').sessions_in_range('2019-01-01',END)
 assert old.equals(d[:len(old)]) and old[-1]==CUT and d[-1]==END
 base=len(old);n=len(d)-base
 keys=['open','high','low','close','volume','div']
 mat={k:src[k][:,ix] for k in keys+['valid','ret','clean','ready','stress','adv']}
 assert mat['ready'][-1].all() and (mat['stress'][-1]==a.stress).all()
 ext={k:np.full((n,len(a)),np.nan) for k in keys}
 evt=np.zeros_like(ext['close'],bool)
 log=[];good=np.zeros(len(ids),bool);watch=good.copy()
 ds=d[base-10:]
 for j,sym in enumerate(a.symbol):
  path=C/'bars'/(sym+'.json')
  if not path.exists():
   log.append(dict(asset=ids[j],symbol=sym,state='missing'));continue
  u,status=read_bar(path,sym,ds,us)
  meta=dict(asset=ids[j],symbol=sym,sha256=digest(path))
  if status!='ok':
   log.append(dict(**meta,state=status));continue
  # The alignment check uses only crossover observations dated on or before CUT.
  r=u.close.to_numpy()[:10]/mat['close'][-10:,j]
  v=u.volume.to_numpy()[:10]/mat['volume'][-10:,j]
  ok=np.isfinite(r+v)&(r>0)&(v>0)
  price_error=np.median(abs(r[ok]-1)) if ok.any() else np.inf
  size_error=np.median(abs(v[ok]-1)) if ok.any() else np.inf
  good[j]=ok.sum()>=8 and price_error<=.005 and abs(r[-1]-1)<=.01 and size_error<=.25
  watch[j]=good[j] and size_error<=.05 and price_error<=.001
  log.append(dict(**meta,state='ok' if good[j] else 'seam',obs=ok.sum(),price_error=price_error,last_error=abs(r[-1]-1),size_error=size_error,strict=watch[j],cash=int(u['div'].gt(0).sum()),splits=int(u.split.sum()),missing=int(u.iloc[10:]['open'].isna().sum())))
  if good[j]:
   for k in keys:ext[k][:,j]=u[k].to_numpy()[-n:]
   evt[:,j]=u.split.to_numpy()[-n:]
 z=pd.DataFrame(log)
 z.to_parquet(P/(m+'_source.parquet'),index=False)
 print(m,z.state.value_counts().to_dict(),flush=True)
 clean=good[None,:]&~evt
 o,h,l,c,v,pay=(ext[k] for k in keys)
 valid=np.isfinite(o+h+l+c+v+pay)&(v>0)&(l>0)&(h>=np.maximum(o,c))&(l<=np.minimum(o,c))&(pay>=0)
 clean&=valid
 prev=np.vstack([mat['close'][-1],c[:-1]])
 with np.errstate(divide='ignore',invalid='ignore'):
  ret=(c+pay)/prev-1
 ret=np.where(clean&(np.abs(ret)<.25),ret,np.nan)
 clean&=np.isfinite(ret)
 for k,x in dict(**ext,clean=clean,valid=valid,ret=ret).items():mat[k]=np.vstack([mat[k],x])
 adv=roll(np.where(mat['valid'],mat['close']*mat['volume'],np.nan),21)
 np.testing.assert_allclose(adv[base-1],mat['adv'][-1],rtol=1.e-7)
 admissible=np.isfinite(roll(mat['ret'],252))&(adv>=1e6)&(roll(mat['ret'],21,'std')>0)
 ready=admissible[base:]&good
 mat['ready']=np.vstack([mat['ready'],ready])
 mat['stress']=np.vstack([mat['stress'],ready&watch&a.stress.to_numpy()])
 mat.update(adv=adv,dates=d.to_numpy(),names=ids.to_numpy(str),tr=a.tr.to_numpy(),base=base)
 np.savez_compressed(C/(m+'_ext.npz'),**mat)
 # Private supplement for reproduction without fetching revised vintages.
 short={k:mat[k][-n:] for k in keys+['ready','stress','clean','ret','valid','adv','dates']}
 np.savez_compressed(P/(m+'_append.npz'),**short,names=mat['names'],tr=mat['tr'],base=base)
 audit=[]
 for t in range(base,len(d)):
  audit.append(dict(market=m,date=d[t],cohort=len(a),downloaded=z.sha256.notna().sum(),accepted=good.sum(),strict=watch.sum(),available=valid[t-base].sum(),split=evt[t-base].sum(),cash=(pay[t-base]>0).sum(),return_gaps=(good&~clean[t-base]).sum(),ready=mat['ready'][t].sum(),stress=mat['stress'][t].sum()))
 pd.DataFrame(audit).to_csv(R/(m+'_bridge.csv'),index=False)
def restore(m):
 a=np.load(P/(m+'_append.npz'));old=archive(m)
 ix=pd.Index(old['names']).get_indexer(a['names']);assert ix.min()>=0
 y={k:np.vstack([old[k][:,ix],a[k]]) for k in a.files if a[k].ndim==2}
 y['dates']=np.r_[old['dates'],a['dates']]
 np.savez_compressed(C/(m+'_ext.npz'),**y,names=a['names'],tr=a['tr'],base=a['base'])
def cluster(r):
 u=r-r.mean(0);u/=np.linalg.norm(u,axis=0)
 return fcluster(linkage(squareform(np.clip(1-u.T@u,0,2),checks=False),method='average'),.20,criterion='distance')
def trailing(p,t,k):
 i=t-np.arange(43)
 def x(s):return p[s][np.ix_(i,k)].T
 scores,use=raw_pairs(x('close'),x('high'),x('low'),x('clean')&x('valid'),x('div')!=0)
 return spread(scores,use)[0]
def design(m,v,h,first,cut):
 pp=ROOT/('cache/screen' if m=='USA' else 'cache/rebuild')
 x=pd.read_parquet(pp/f'{m}_features.parquet')
 y=pd.read_parquet(pp/f'{m}_outcomes.parquet')
 features0=list(x.columns[:16])
 assert features0[0]=='rev1' and features0[-1]=='vrel21'
 y=y[y['view'].eq(v)&y.H.eq(h)&(y.sid+1+h+h<first)&(y.sid+1+h<=cut)&((y.sid-252)%h==0)]
 x=x[x['view'].eq(v)&x.sid.isin(y.sid)]
 w=x.merge(y[['asset','sid','y_resid','fwd','y_vol','maturity']],on=['asset','sid'],validate='1:1')
 assert len(w)==len(y) and pd.to_datetime(w.maturity).max()<=CUT
 train=[];labels=[];used=[]
 for sid,g in w.groupby('sid',sort=True):
  ok=np.isfinite(g[['fwd','y_vol','y_resid']]).all(axis=1)
  if ok.sum()<10 or ok.mean()<.8:continue
  b=transforms(g[features0].to_numpy(),np.full(len(g),''))
  trim=g.y_resid.notna().to_numpy()
  train.append(b[trim]);labels.append(g.y_resid.to_numpy()[trim]);used.append(sid)
 assert np.diff(used).min()>=h and max(used)+1+h+h<first and max(used)+1+h<=cut
 return np.vstack(train),np.concatenate(labels),features0,used
def score(m):
 confirm()
 p=dict(np.load(C/f'{"USA" if m=="USA" else "EU"}_ext.npz'))
 d=pd.DatetimeIndex(p['dates']);names=p['names'];cut=int(p['base'])-1
 feat=features(dict(ret=p['ret'],volume=p['volume'],split=np.ones_like(p['ret'])))
 plan=[];blocks=[];members=[];meta=[]
 for h in [5,21]:
  tests=np.arange(504,len(d)-h-1,h);tests=tests[tests>cut]
  assert len(tests)>0
  for v in ['RESEARCH','STRESS']:
   train,y,cols,fit=design(m,v,h,tests[0],cut)
   f=dict(market=m,view=v,H=h)
   plan.append(dict(**f,first_train=fit[0],last_train=fit[-1],n_train=len(fit),rows=len(y),last_label=fit[-1]+1+h,first_signal=tests[0],last_signal=tests[-1],n_test=len(tests),cut=cut,first_date=d[tests[0]],last_date=d[tests[-1]],end=d[tests[-1]+h+1]))
   for t in tests:
    ready=p['stress' if v=='STRESS' else 'ready'][t].copy()
    if m=='TR':ready&=p['tr']
    hist=p['ret'][t-62:t+1]
    k,pool,groups=winners(hist,p['adv'][t],ready,names)
    assert len(k)>=10 and p['adv'][t,k].min()>=1.e6
    best=np.zeros(groups.max()+1);np.maximum.at(best,groups,p['adv'][t,pool])
    np.testing.assert_allclose(np.sort(best),np.sort(p['adv'][t,k]))
    z=np.column_stack([feat[j][t,k] for j in cols]);assert np.isfinite(z).all()
    # Independent prefix reconstruction, exact windows up to 252 sessions.
    test=features(dict(ret=p['ret'][t-253:t+1,k],volume=p['volume'][t-253:t+1,k],split=np.ones((254,len(k)))))
    np.testing.assert_allclose(z,np.column_stack([test[c][-1] for c in cols]),rtol=.000001,atol=.000001)
    q=transforms(z,np.full(len(k),''))
    if t==tests[0]:
     from sklearn.linear_model import Ridge
     from lightgbm import LGBMRegressor
     ridge=Ridge(alpha=1000.,solver='cholesky').fit(train,y)
     tree=LGBMRegressor(objective='huber',n_estimators=40,num_leaves=7,max_depth=3,min_child_samples=100,colsample_bytree=.7,learning_rate=.04,reg_lambda=10.,n_jobs=1,random_state=42,deterministic=True,force_col_wise=True,verbosity=-1).fit(train,y)
    pred=np.column_stack([ridge.predict(q),tree.booster_.predict(q,num_threads=1)])
    sig=rankdata(pred,axis=0).mean(1)/len(k)
    spread0=trailing(p,t,k)
    assert np.isfinite(spread0).all()
    w=pd.DataFrame(dict(**f,sid=t,asset=names[k],adv21=p['adv'][t,k],cluster_id=cluster(hist[:,k]),date=d[t],entry=d[t+1],maturity=d[t+1+h],flex=spread0,mix_resid=sig,mom63=feat['mom63'][t,k]))
    blocks.append(w)
    members.append(pd.DataFrame(dict(**f,sid=t,asset=names[pool],group=groups,adv=p['adv'][t,pool],kept=np.isin(pool,k))))
    meta.append(pd.DataFrame(z,columns=cols).assign(**f,sid=t,asset=names[k]))
    print(m,h,v,d[t].date(),len(pool),len(k),flush=True)
 pd.concat(meta,ignore_index=True).to_parquet(P/f'{m}_features.parquet',index=False)
 pd.concat(members,ignore_index=True).to_parquet(P/f'{m}_members.parquet',index=False)
 pd.concat(blocks,ignore_index=True).to_parquet(P/f'{m}_predictions.parquet',index=False)
 pd.DataFrame(plan).to_csv(R/f'{m}_folds.csv',index=False)
def labels(m):
 confirm()
 p=dict(np.load(C/f'{"USA" if m=="USA" else "EU"}_ext.npz'))
 d=pd.DatetimeIndex(p['dates'])
 w=pd.read_parquet(P/f'{m}_predictions.parquet')
 j=pd.Index(p['names']).get_indexer(w.asset)
 u=w.sid.to_numpy()+1;b=u+w.H.to_numpy()
 assert (j>=0).all() and (d[b]==w.maturity).all() and d[b].max()<=END
 pre=lambda x:np.vstack([np.zeros((1,x.shape[1])),x.cumsum(0)])
 bad=pre(~p['clean']);cash=pre(np.nan_to_num(p['div']))
 ok=(bad[b+1,j]-bad[u,j])==0
 w['cash']=cash[b+1,j]-cash[u+1,j]
 w['open_t1']=p['open'][u,j];w['open_end']=p['open'][b,j]
 w['exit']=w.maturity;w['early']=False
 w['gross']=((w.open_end+w.cash)/w.open_t1-1).where(ok)*10000.
 w['used']=(w.groupby(I).gross.transform('count')>=10)&(w.gross.notna().groupby([w[k] for k in I]).transform('mean')>=.8)
 w.to_parquet(P/f'{m}_new.parquet',index=False)
if __name__=='__main__':
 op=sys.argv[1]
 for m in sys.argv[2:]:dict(extend=extend,restore=restore,score=score,labels=labels)[op](m)
