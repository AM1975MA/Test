from checks import *
import sys
from scipy.sparse.csgraph import connected_components
def rankings(w):
 # Inherited row order preserves the same tie convention as K.
 def rank(name):return w.groupby(D,sort=False)[name].rank(method='first',ascending=False).astype(int)
 w=w.copy().reset_index(drop=True);w['rm']=rank('mom63');w['ra']=rank('mix_resid')
 masks=np.zeros(len(w),bool);previous=np.zeros(len(w),bool)
 codes,ids=pd.factorize(w.asset,sort=True)
 for _,x in w.groupby(KEY):
  old=np.zeros(len(ids),bool);young=old.copy();last=None
  for t,g in x.groupby('sid',sort=True):
   if last is not None:assert t-last==int(g.H.iloc[0])
   k=g.index.to_numpy();ix=codes[k];r=g.rm.to_numpy()
   previous[k]=old[ix]
   kept=old[ix]&((r<=20)|(young[ix]&(r<=30)))
   ix0=np.argsort(np.where(kept,0,r),kind='stable')[:10]
   masks[k[ix0]]=True
   now=ix[ix0];young[:]=False;young[now]=~old[now];old[:]=False;old[now]=True
   last=t
 w['MP']=masks;w['prior']=previous
 assert w.groupby(D).MP.sum().eq(10).all()
 # One voluntary incumbent. Forced exits are never signals.
 w['out']=w.prior&(w.rm==w.rm.where(w.prior).groupby([w[k] for k in D]).transform('max'))
 for key in ['rm','ra']:
  z=w[key].where(~w.prior)
  w['e'+key]=z.where(z<=20).groupby([w[k] for k in D]).rank(method='first')
 w['proposed']=(w.erm<=10)|(w.era<=10)
 assert not (w.proposed&w.prior).any()
 return w
def market_inputs(w,p):
 d=pd.DatetimeIndex(p['dates']);names=pd.Index(p['names'])
 ix=names.get_indexer(w.asset);i=w.sid.to_numpy()
 assert ix.min()>=0 and (d[i]==w.date).all() and (d[i+1]==w.entry).all() and (d[i+1+w.H.to_numpy()]==w.maturity).all()
 assert p['ready'][i,ix].all() and p['stress'][i[w['view'].eq('STRESS')],ix[w['view'].eq('STRESS')]].all()
 adv=np.zeros(len(w))
 for lag in range(21):adv+=p['close'][i-lag,ix]*p['volume'][i-lag,ix]/21
 np.testing.assert_allclose(adv,w.adv21,rtol=1.e-7);assert adv.min()>=1.e6
 w['j']=ix;w['beta']=0.;w['vol']=0.
 out=np.zeros((len(w),2))
 for _,idx in w.groupby(D).indices.items():
  t=i[idx[0]];hist=p['ret'][t-62:t+1,ix[idx]]
  assert np.isfinite(hist).all()
  bm=hist.mean(axis=1);bm-=bm.mean()
  out[idx,0]=(bm@hist)/(bm@bm)
  out[idx,1]=hist[-21:].std(axis=0,ddof=1)
 w[['beta','vol']]=out
 w['group']=w.groupby(D+['cluster_id']).mix_resid.transform('mean')
 w['within']=w.mix_resid-w['group']
 assert np.isfinite(w[['vol','beta','mom63','flex','group','within']]).all().all()
 return w
def clones(m,new,w,p):
 loc=K/'private'/('epi' if m=='USA' else 'xesc') if new else I/'cache'/('screen' if m=='USA' else 'rebuild')
 u=pd.read_parquet(loc/f'{m}_members.parquet').rename(columns={'kept':'keep','group':'cluster','adv':'adv21'})
 keys=(['H'] if new else [])+['view','sid']
 u=u.merge(w[keys].drop_duplicates(),on=keys,validate='m:1')
 u['ix']=pd.Index(p['names']).get_indexer(u.asset)
 assert u.ix.min()>=0 and u.adv21.min()>=1e6
 g=u.groupby(keys+['cluster']);assert g.keep.sum().eq(1).all()
 np.testing.assert_allclose(g.adv21.max(),u[u.keep].groupby(keys+['cluster']).adv21.max())
 assert len(w.merge(u[u.keep],on=keys+['asset'],validate='m:1'))==len(w)
 # Rebuild connected components and winners on each observed pre-clone pool.
 for key,q in u.groupby(keys,sort=False):
  t=key[-1];j=q.ix.to_numpy()
  h=p['ret'][t-62:t+1,j];z=h-h.mean(0);z/=np.linalg.norm(z,axis=0)
  lab=connected_components(z.T@z>.98,directed=False)[1]
  pos=np.lexsort((p['names'][j],-q.adv21.to_numpy(),lab))
  keep=pos[np.r_[True,np.diff(lab[pos])!=0]]
  assert np.array_equal(np.sort(keep),np.flatnonzero(q.keep)),(m,key)
 return len(u),u.keep.sum()
def supplementary(p,w,lag,hold):
 # Additional probes never modify eligibility. No imputed prices after exits or missing sessions.
 t=w.sid.to_numpy()+lag;j=w.j.to_numpy();h=np.broadcast_to(hold,len(w))
 b=t+h;end=len(p['dates'])
 safe=(b<end);b=np.minimum(b,end-1)
 good=safe&p['valid'][t,j];cash=np.zeros(len(w))
 for k in range(1,22):
  use=k<=h;u=np.minimum(t+k,end-1)
  good[use]&=p['clean'][u[use],j[use]]
  cash[use]+=p['div'][u[use],j[use]]
 op=p['open'][t,j];close=p['open'][b,j]
 good&=np.isfinite(op+close+cash)&(op>0)&(close>0)&(~w.early.to_numpy())
 return np.where(good,(close+cash)/op,np.nan),np.where(good,close/op,np.nan)
def outcomes(w,p):
 a=w[w.proposed|w.out].copy()
 a['total']=1+a.gross/1e4
 a['mark']=a.open_end/a.open_t1
 # Cessations use K's final cash. No second dividend or second terminal settlement.
 a.loc[a.early,'mark']=a.loc[a.early,'total']
 assert a.loc[a.total.notna(),'mark'].notna().all()
 a['five'],a['mark5']=supplementary(p,a,1,5)
 a['delay'],a['markD']=supplementary(p,a,2,a.H.to_numpy())
 ok=a.H.eq(5)&a.five.notna()&a.total.notna()
 np.testing.assert_allclose(a.loc[ok,'five'],a.loc[ok,'total'],atol=1.e-9)
 return a
def run():
 green();q=authority();assert digest(K/'SHA256.txt')==digest(R/'parent_manifest.txt')
 hist=pd.read_parquet(K/'private/history_input.parquet')
 assert len(hist)==376696
 log=[];blocks=[];checks=[];folds=[];candidates=[]
 for new in [False,True]:
  period='extra' if new else 'history'
  ref=pd.read_parquet(K/'private'/('corrected_tickets.parquet' if new else 'history_tickets.parquet'))
  ref=ref[ref.method=='MP']
  for m in ['USA','EU','TR']:
   print('input',m,period,flush=True)
   us=m=='USA';region='USA' if us else 'EU';path='epi' if us else 'xesc'
   if m!='TR':
    f=(K/'cache'/path/(region+'_ext.npz')) if new else I/'cache/rebuild'/(region+'_daily.npz')
    archive=np.load(f);p={k:archive[k] for k in ['names','dates','ready','stress','valid','clean','close','open','volume','div','ret']}
    checks.append(dict(file=str(f),sha=digest(f)))
   if new:
    w=pd.read_parquet(K/'private'/path/f'{m}_new.parquet')
    a=pd.read_csv(K/'results'/path/f'{m}_folds.csv')
    assert (a.last_label+a.H<a.first_signal).all()
    assert w.date.min()>pd.Timestamp('2026-11-02') and w.maturity.max()<=pd.Timestamp('2026-12-29')
   else:
    w=hist[hist.market==m].copy()
    a=pd.read_csv(I/'results'/('screen_folds.csv' if us else 'folds.csv'))
    a=a[a.market==m];assert (a.max_label+a.H<a.first_test).all() and (a.max_label==a.last_fit+1+a.H).all()
    assert w.maturity.max()<=pd.Timestamp('2026-11-02')
   folds.append(a.assign(period=period))
   if us:assert not w.asset.isin(q['additional_quarantine_USA']+['BTF','FRAK','WBND','FFR']).any()
   if new and us:assert not w.asset.isin('BSCQ BSJQ BSMQ IBTG XRPI'.split()).any()
   assert not w.duplicated(E).any()
   w=rankings(w)
   v=ref[ref.market==m]
   assert len(w[w.MP].merge(v,on=E,validate='1:1'))==len(v)==w.MP.sum()
   w=market_inputs(w,p)
   n,k=clones(m,new,w,p)
   print('clones',m,n,k,flush=True)
   if not new:
    extra=pd.read_parquet('../j01/private/'+m+'.parquet',columns=E+['asof_ok','holding_alert','alert'])
    w=w.merge(extra,on=E,validate='1:1',how='left')
    assert w.asof_ok.notna().all()
    w['flag']=~w.asof_ok|w.holding_alert|w.alert
   else:w['flag']=False
   w['period']=period
   # Only decision variables enter the immutable candidate list.
   sel=w[w.proposed|w.out]
   candidates.append(sel[['period']+E+['date','entry','maturity','prior','out','proposed','rm','ra','group','within','beta','vol','flex','adv21','mom63','cluster_id']])
   for key,b in w.groupby(KEY):
    log.append(dict(**dict(zip(KEY,key)),period=period,signals=b.sid.nunique(),rows=len(b),minimum=b.adv21.min(),missing=b.gross.isna().sum(),early=b.early.sum(),risk_flags=b.flag.sum() if not new else np.nan,choices=b.proposed.sum(),voluntary=b.out.sum(),pool_region=n,kept_region=k))
   blocks.append(outcomes(w,p))
   print('done',m,len(blocks[-1]),flush=True)
 x=pd.concat(candidates,ignore_index=True);x.to_parquet(P/'proposals.parquet',index=False)
 pd.concat(blocks,ignore_index=True).to_parquet(P/'labels.parquet',index=False)
 pd.concat(folds,ignore_index=True).to_csv(R/'folds_parent.csv',index=False)
 pd.DataFrame(log).to_csv(R/'coverage.csv',index=False)
 pd.DataFrame(checks).to_csv(R/'matrix_hash.csv',index=False)
 (R/'proposals.sha256').write_text(digest(P/'proposals.parquet')+'  private/proposals.parquet\n')
if __name__=='__main__':run()
