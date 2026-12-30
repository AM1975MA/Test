from checks import *
import subprocess,sys,pytest
from models import walk
from audit import ledger
@pytest.fixture(scope="module")
def hist():return pd.read_parquet(P/'daily.parquet').query("period=='history' & valid")
def test_seals():
 green()
 for l in (R/'frozen.txt').read_text().splitlines():
  value,f=l.split()
  assert digest(f)==value
 assert pd.read_csv(R/'random.csv').holm.min()>.05
 assert pd.read_csv(R/'confirmation.csv').p.min()>.05
def test_fail_closed():
 assert authority()['required']==12
 for s in ('02','03'):
  assert subprocess.run([sys.executable,'checks.py','--require-'+s]).returncode==2
 gate=json.loads((R/'gate01L.json').read_text())
 assert not any(gate[k] for k in ['allow_02','allow_03','economic21','economic5','official_portfolio'])
def test_clock():
 f=pd.read_csv(R/'folds.csv')
 assert (f.n_train>=20).all() and (f.gap>=f.H).all() and (f.last_label+f.H<f.sid).all()
 p=pd.read_parquet(P/'proposals.parquet')
 assert p.adv21.min()>=1000000 and (p.entry>p.date).all() and (p.maturity>p.entry).all()
 assert not p.duplicated(E).any()
 assert not (p.prior&p.proposed).any()
 assert p.loc[p.out,'prior'].all()
def test_no_future():
 z=pd.read_parquet(P/'pairs.parquet')
 for key,q in z.groupby(KEY):
  w=q.sort_values(['sid','asset']).reset_index(drop=True).copy()
  cut=int(w.loc[w.A.notna(),'sid'].median())
  ref=w.loc[w.sid<=cut,['A','B','G','seA','seB','seG']].copy()
  w.loc[w.sid>=cut,'net']+=500
  w.loc[w.sid>cut,'dm']*=2
  a,_=walk(w,check=False)
  np.testing.assert_allclose(a.loc[ref.index,ref.columns],ref,atol=1e-8,equal_nan=True)
  assert (a.A.sub(w.A).abs()>1.e-6).any()
def test_strategy():
 for f,expected in [(1,-2),(.5,-3)]:
  assert trade(1.,1.,0.,0.,1.,1.,f)==expected
  assert trade(1.,1.,40.,20.,1.,1.,f)<expected
 z=pd.read_parquet(P/'labels.parquet').merge(pd.read_parquet(P/'payments.parquet'),on=E,how='left',validate='1:1',suffixes=('','_hist'))
 z['cash']=z.cash_hist.where(z.period=='history',z.cash)
 t=pd.read_parquet(P/'choices.parquet')
 assert ledger(t,z)==len(t)-52==9688
 assert t.groupby('uid').asset0.nunique().max()==1
 assert t.groupby('uid').policy.nunique().min()==5
def test_timing(hist):
 for name in ['A','B','G','M','R']:
  v=hist[hist[name+'_net'].notna()].copy()
  freq=v.groupby(KEY+[v.date.dt.year])[name+'_buy'].transform('mean')
  act=v[name+'_buy'].astype(float)
  np.testing.assert_allclose(v[name+'_timing'],(act-freq)*v[name+'_net'])
def test_results(hist):
 t=pd.read_csv(R/'Alfy_01L.csv').set_index(KEY)
 for k,x in hist.groupby(KEY):
  y=x.A_net-x.B_net
  assert y.count()==t.loc[k,'n']
  assert abs(y.mean()-t.loc[k,'mean'])<1e-7
  np.testing.assert_allclose(x.A_net-x.G_net+x.G_net-x.B_net,y,atol=1e-7)
  assert np.isclose((x.A_net-x.peer).mean(),t.loc[k,'vs_peers'])
  if k[-1]==21:
   q=x[x.A_tail.notna()&x.B_tail.notna()]
   assert len(q)>0
   np.testing.assert_allclose(q.A_first5-q.B_first5+q.A_tail-q.B_tail,q.A_net-q.B_net,atol=1.e-7)
 assert not t.economic.any()
def test_mechanism():
 a=pd.read_csv(R/'diagnostic.csv')
 assert len(a)==168 and not a[a.measure.str.startswith('gross_')].holm.lt(.05).any()
 assert len(a[(a.measure=='net_C')&(a.H==5)&(a.holm<.05)])==6
 assert len(pd.read_parquet(P/'event_hits.parquet'))==0
 assert pd.read_csv(R/'audit.csv').max_error.max()<5e-6
