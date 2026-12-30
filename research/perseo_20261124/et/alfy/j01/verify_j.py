from common_j import *
from confirm_j import verified
import pytest,subprocess,sys
def get(name):return pd.read_csv(R/(name+'.csv'))
def test_random():
 verified();assert '20 passed' in (R/'replica.txt').read_text()
 a=get('random');b=get('confirmation')
 assert len(a)==len(b)==10 and a.holm.min()>.05 and a.p.min()<.05
 assert b.p.min()>.05 and b.replicas.eq(1000).all()
 np.testing.assert_allclose(b.holm,holm(b.p))
def test_gate():
 q=json.loads((R/'gate01J.json').read_text())
 assert q['required']==12 and q['certified']==0 and q['adv21']==10**6
 assert q['stageI_manifest']==json.loads((R/'preflight.json').read_text())['parent']
 for k in ['02','03']:
  assert subprocess.run([sys.executable,'gate_j.py','--require-'+k]).returncode==2
def test_parent():
 s=get('Alfy_01J').merge(get('control_I'),on=KEY,validate='1:1',suffixes=('','_I'))
 assert len(s)==12
 for x,y in [('dates','n_I'),('ic','mean'),('between','between_cluster'),('within','within_cluster'),('complete','top_n'),('common','compared'),('net_full','top_net'),('full_delta','net_vs_mom'),('gross_delta','gross_vs_mom')]:
  np.testing.assert_allclose(s[x],s[y],atol=2.e-5)
def test_spread():
 x=np.ones((4,42))*.0004;valid=np.ones_like(x,dtype=bool)
 valid[1,:21]=False;valid[2,:22]=False;x[3]=-1
 v,a,n,q=spread(x,valid)
 np.testing.assert_allclose(v,[200,200,np.nan,0])
 assert a[1]==42 and n[2]==20 and q[3]<0
def test_cross():
 z,w=cross(np.array([1.1,.9,1,1,0]),np.array([1,1,1,0,1]))
 np.testing.assert_allclose(z,[.1,0,0,1,0]);np.testing.assert_allclose(w,[0,.1,0,0,1])
def test_cluster():
 a=pd.read_parquet(P/'clusters.parquet')
 np.testing.assert_allclose(a.ic,a.within+a.between,atol=1.e-10)
 np.testing.assert_allclose(a.all_top,a.base+a.internal,atol=1.e-8)
 np.testing.assert_allclose(a.matched,a.peer+a.selection,atol=1.e-8)
 x=np.array([1,1,2,2])
 np.testing.assert_allclose(decompose(x,x,x),[1,1,0])
 np.testing.assert_allclose(decompose([1,2,1,2],[2,1,2,1],x),[-1,0,-1])
def test_contrasts():
 v=get('clusters');v=v[v.period=='all']
 for k in ['within','gap','selection','ic']:
  np.testing.assert_allclose(v[k+'_holm'],holm(v[k+'_p']))
 q=get('Alfy_01J')
 np.testing.assert_allclose(q.holm,holm(q.p));assert q.holm.min()>.05 and q.within_holm.min()>.05
 np.testing.assert_allclose(q.gross_delta-q.increment_fee-q.increment_var,q.delta)
 np.testing.assert_allclose(q.cost_resize,q.spread_resize+q.fee_resize)
 assert len(json.loads((R/'Alfy_01J.json').read_text()))==12
@pytest.mark.parametrize('m',MARKETS)
def test_panel(m):
 a=pd.read_parquet(P/(m+'.parquet'))
 g=json.loads((R/'gate01J.json').read_text())
 assert a.adv21.min()>=1.e6 and a.market.eq(m).all()
 assert not a.asset.isin(g['additional_quarantine_USA']+['BTF','WBND','FRAK','FFR']).any()
 assert not a.duplicated(I+['asset']).any() and a.groupby(I).used.nunique().max()==1
 assert a.known.le(a.date).all() and (a.date<a.entry).all() and (a.exit<=a.maturity).all() and (a.exit>=a.entry).all()
 assert (a.spread_bps.isna()==a.cash_flag).all() and a.flex.ge(0).all() and a.span.between(21,42).all() and a.pair_count.eq(21).all()
 b=a[~a.prior_missing]
 np.testing.assert_allclose(b.flex,b.spread_bps,atol=.0001)
 np.testing.assert_allclose(a.gross-a.groupby(I).gross.transform('mean'),a.gross_edge,atol=1.e-8)
 if m!='USA':assert a.release.le(a.date).all()
@pytest.mark.parametrize('m',MARKETS)
def test_trades(m):
 a=pd.read_parquet(P/(m+'_ledger.parquet'))
 g=a.groupby(I+['method']);assert g.size().eq(10).all()
 assert (a.original[a.method=='original']<=10).all() and (a.momentum[a.method=='momentum']<=10).all()
 assert a.retained.sum()==(~a['last']).sum() and a.new.sum()==a['last'].sum()
 assert a.tickets.between(0,2).all() and a.repl_tickets.between(0,2).all()
 b=a.groupby(KEY+['method','asset'])
 prior=b.mark.shift()
 keep=a.retained
 assert (b.sid.shift()[keep]+a.H[keep]==a.sid[keep]).all()
 np.testing.assert_allclose(a.buy[keep]+b.sell.shift()[keep],abs(1-prior[keep]))
 q=pd.read_parquet(P/'paired.parquet')
 z=q[q.market.eq(m)].set_index(I)
 for method,s in [('original',''),('momentum','_m')]:
  u=a[a.method.eq(method)].groupby(I)
  ok=u.gross.count().eq(10)&u.used.all()
  assert z['ok'+s].sort_index().equals(ok.sort_index())
  assert z['edge'+s][~z['ok'+s]].isna().all()
  np.testing.assert_allclose(z['resize'+s].sort_index(),u['resize'].mean().where(ok).sort_index())
def test_venues():
 z=pd.read_parquet(P/'matched.parquet');u=z[z.ok]
 assert (u.observed>0).all() and u.days.min()>0 and z[~z.ok].observed.isna().all()
 assert u[u.venue!='ARCX-CLOSE'].lag.between(0,300).all()
 assert u[u.external].days.min()>=69 and u[~u.external].days.max()<40
 assert not z.duplicated(KEY+['venue','day','slot','asset']).any()
 a=get('quotes')
 for key,q in u.groupby(KEY+['venue']):
  w=a[(a['sample']=='all')&(a.day=='ALL')&(a.slot=='ALL')].set_index(KEY+['venue']).loc[key]
  x=q.groupby('asset')['observed'].median()
  assert len(x)==w.obs and len(q)==w.observations
  np.testing.assert_allclose(x.median(),w.observed)
def test_basis():
 b=pd.read_parquet(P/'basis.parquet');x=b[b.large]
 assert set(x.asset)=={'ITA','QUAL'}
 np.testing.assert_allclose(x.vol_ratio,x.asset.map({'QUAL':4,'ITA':3}),rtol=.002)
 assert x.dollar_ratio.between(.99,1.01).all()
def test_consistency():
 a=get('rotation');k=KEY+['period']
 t=get('themes').groupby(k).net_part.sum().reset_index().merge(a,on=k)
 assert len(t)==6
 np.testing.assert_allclose(t.net_part,t.delta,atol=1.e-9)
 v=get('sensitivity');assert len(v)==36*27
 u=v[v.scenario.eq('resize')&v.fee.eq(10)&v.multiple.eq(1)].merge(a,on=k)
 np.testing.assert_allclose(u['mean'],u.delta)
 r=get('recovery');r=r[r.group.isin(['strict8','recovered'])]
 np.testing.assert_allclose(r.groupby(k).n.sum(),a.set_index(k).sort_index().common)
def test_coverage():
 t=get('coverage');a=t[t['sample']=='universe']
 assert a.n.sum()==376696 and a.missing21.sum()==113379 and a.extended_missing.sum()==0
 assert a.lost_other.sum()==0 and a.min_adv.min()>=1.e6
