from core_m import *
from gate_m import state
from coverage_m import attach
import pytest,subprocess,sys
from scipy.stats import ttest_1samp
def test_fail_closed():
 assert json.loads((R/'gate01M.json').read_text())==state()
 assert not (R/'preflight.json').exists()
 for s in ('--market','--require-02','--require-03'):
  assert subprocess.run([sys.executable,'gate_m.py',s]).returncode==2
def test_recompute_pvalues():
 x=pd.read_csv(R/'noise.csv').assign(sample='original')
 y=pd.read_csv(R/'confirmation.csv')
 for key,g in pd.concat([x,y]).groupby('sample'):
  pp=[]
  for row in g.itertuples():
   a=pd.read_parquet(P/'noise.parquet');b=pd.read_parquet(P/'confirmation.parquet')
   w={'original':a,'replica':b,'pooled':pd.concat([a,b])}[key]
   s=w[w.H==row.H][row.key]
   assert len(s)==row.n
   t,p=ttest_1samp(s,0)
   np.testing.assert_allclose([s.mean(),t,p],[row.mean,row.t,row.p],atol=1.e-12)
   pp.append(p)
  np.testing.assert_allclose(holm(pp),g.holm,atol=1.e-12)
  assert (g.holm<.05).sum()==1
def test_return_accounting():
 t=pd.read_csv(R/'attribution.csv')
 data=np.load(P/'returns.npz')
 for r in t.itertuples():
  x=data[r.policy+str(r.H)]
  if r.sample=='original':x=x[:1536]
  if r.sample=='replica':x=x[1536:]
  assert x.shape==(r.n,2,38)
  ret=x[:,0,:]
  sr=np.mean(ret.mean(1)/ret.std(1,ddof=1))*np.sqrt(252/r.H)
  np.testing.assert_allclose([sr,ret.mean()*1.e4,x[:,1,:].mean(),sr-r.known_vol_SR],[r.sample_SR,r.active_bps,r.ic_mean,r.denominator_effect],atol=1.e-10)
  assert abs(r.ic_sd/r.expected_ic_sd-1)<.09
def test_causal_witness():
 from audit_noise import sentinel,extract,predict as direct
 # Deterministic shapes for unit tests; the only simulations are the stored two samples.
 t=np.arange(65*20).reshape(1,65,20)
 d=.01*np.sin(t*.015+t*t*.001)
 f=np.cos(t[:,:60]*.28)
 x,y=extract(d,f,np.stack([np.sin(f),np.cos(f),np.sin(t[:,:60]*.002)],axis=-1))
 for k in (4,6):assert sentinel(x,y,direct(x,y,k),d,f,np.stack([np.sin(f),np.cos(f),np.sin(t[:,:60]*.002)],axis=-1),k,21)<1.e-9
def test_publication():
 a=pd.read_parquet(P/'mapping.parquet')
 z=a[a.matched]
 assert ((z.date>=z.avail)&(z.date>z.filed)&(z.date>z.id_filed)&(z.date>=z.id_date)&(z.date>=z.reverse_date)&(z.date>=z.version)&(z.days.between(1,210))).all()
 assert not z[['leveraged','ambiguous','reused','conflict']].any().any()
 assert z.adv21.min()>=1000000
 assert not z.duplicated(KEY+['date','series']).any()
def test_no_revision_backdating():
 # A late amendment for a past quarter is not smeared over earlier dates.
 d=pd.Timestamp('2026-03-01')
 t=pd.to_timedelta
 ids=pd.DataFrame(dict(asset=['X'],series=['S'],avail=[d],filed=[d-t('1d')],leveraged=[False]))
 v=pd.DataFrame(dict(asset=['X']*5,date=[d+t(f'{i}d') for i in [0,2,7,10,11]]))
 b=pd.DataFrame(dict(series=['S']*4,avail=[d+t(f'{i}d') for i in [1,5,9,11]],period=[d-t('90d'),d-t('90d'),d-t('4d'),d-t('90d')],filed=[d+t(f'{i}d') for i in [0,3,7,10]],valid=True,accession=['a','b','c','d'],version=d))
 out=attach(v,ids,b)
 assert out.accession.fillna('-').tolist()==['-','a','b','c','c']
 assert out.matched.tolist()==[False,True,True,True,True]
def test_key_schema():
 k=pd.read_parquet(P/'keys.parquet')
 assert set(k.columns)==set(KEY+['sid','date','asset','adv21','cluster_id'])
 assert len(k)==376696 and k.adv21.min()>=1.e6
 cov=pd.read_csv(R/'coverage.csv')
 assert len(cov)==12 and cov[cov.market!='USA'].matched.isna().all()
 assert cov[cov.market=='USA'].possible_test.min()==4
def test_sources():
 assert len(pd.read_csv(R/'nport.csv'))==28 and len(pd.read_csv(R/'ncen.csv'))==31
 a=pd.read_parquet(P/'nport.parquet')
 s=a[a.valid]
 np.testing.assert_allclose((s.sales-s.redemptions)/s.nav,s.net_flow,atol=1.e-10)
 assert (s.avail>s.filed).all() and (s.avail>=s.version).all()
def test_final_mapping():
 keys=pd.read_parquet(P/'keys.parquet').query("market=='USA'")
 ids=pd.read_parquet(P/'identities.parquet')
 funds=pd.read_parquet(P/'nport.parquet')
 got=attach(keys,ids,funds)
 exp=pd.read_parquet(P/'mapping.parquet')
 pd.testing.assert_frame_equal(got.convert_dtypes(),exp.convert_dtypes())
