from engine_k import *
import pytest,subprocess,sys
def get(s):return pd.read_csv(R/(s+'.csv'))
def priv(s):return pd.read_parquet(P/(s+'.parquet'))
def test_gate():
 q=json.loads((R/'gate01K.json').read_text())
 assert (q['certified'],q['required'],q['adv21'],q['passed_primary'])==(0,12,1000000,0)
 assert not any(q[k] for k in ['allow_02','allow_03','independent','verified_execution_costs','executable'])
 for n in ['02','03']:assert subprocess.run([sys.executable,'gate_k.py','--require-'+n]).returncode==2
def test_noise(tmp_path,monkeypatch):
 import common_k,confirm_k,shutil
 shutil.copyfile(R/'parent_manifest.txt',tmp_path/'SHA256.txt')
 monkeypatch.setattr(common_k,'J',tmp_path)
 confirm_k.confirm()
 a=get('random');b=get('confirmation')
 assert len(a)==24 and (a.p<.05).sum()==2 and a.holm.min()>.05 and a.paths.eq(384).all()
 np.testing.assert_allclose(a.holm,holm(a.p))
 assert b.paths.eq(1536).all() and len(b)==2 and b.p.min()>.05
 from scipy.stats import ttest_1samp
 np.testing.assert_allclose(ttest_1samp(priv('confirm'),0).pvalue,b.p)
def test_retention():
 r=np.arange(1,36)
 for idx,fresh,yes in [(19,False,True),(20,False,False),(29,True,True),(30,True,False)]:
  old=np.zeros(35,bool);old[idx]=True
  pick,young=stable(r,old,old&fresh)
  assert pick.sum()==10 and pick[idx]==yes and not young[idx]
  if idx==29:assert not stable(r,pick,young)[0][idx]
def test_time_invariance():
 a=priv('USA_new').query("view=='RESEARCH' and H==5").copy()
 cut=a.sid.unique()[2]
 w=select(a)[0]
 a['gross']=12345;a['used']=False;a['exit']=a.date
 assert np.array_equal(w,select(a)[0])
 a.loc[a.sid>cut,'mix_resid']*=-50
 assert np.array_equal(w[a.sid<=cut],select(a[a.sid<=cut])[0])
 assert np.array_equal(w[a.sid<=cut],select(a)[0][a.sid<=cut])
def test_parent():
 assert '17 passed' in (R/'replica.txt').read_text()
 a=get('Alfy_01K').merge(get('control_J'),on=KEY,validate='1:1')
 assert len(a)==12
 for k,l in [('changes_A','replacement'),('changes_M','replacement_m'),('history_A_M','delta'),('history_A_M_n','common'),('ic_A','ic')]:
  np.testing.assert_allclose(a[k],a[l],atol=2.e-7)
def test_frozen():
 ls=(R/'frozen.txt').read_text().splitlines()
 assert len(ls)==13 and all(digest(l[66:])==l[:64] for l in ls)
@pytest.mark.parametrize('m',MARKETS)
def test_clones_timing(m):
 a=priv(m+'_predictions');b=priv(m+'_members')
 f=get(m+'_folds')
 assert not a.duplicated(I+['asset']).any() and a.adv21.min()>=1.e6 and b.adv.min()>=1.e6
 assert (f.last_train+1+f.H==f.last_label).all() and (f.last_label+f.H<f.first_signal).all()
 assert (f.last_label<=f.cut).all() and (f.cut<f.first_signal).all()
 assert (a.date>'2026-11-02').all() and (a.maturity<='2026-12-29').all()
 g=b.groupby(I+['group'])
 assert g.kept.sum().eq(1).all()
 np.testing.assert_allclose(g.adv.max(),b[b.kept].groupby(I+['group']).adv.max())
 assert len(a.merge(b[b.kept],on=I+['asset'],validate='1:1'))==len(a)==b.kept.sum()
 tab=priv(m+'_new')
 pd.testing.assert_frame_equal(tab[a.columns],a)
 p=np.load(P/('USA_append.npz' if m=='USA' else 'EU_append.npz'))
 i=tab.sid.to_numpy()-int(p['base']);j=pd.Index(p['names']).get_indexer(tab.asset)
 assert min(i)>=0 and min(j)>=0
 if m=='TR':assert p['tr'][j].all()
 assert p['ready'][i,j].all()
 np.testing.assert_allclose(p['adv'][i,j],tab.adv21)
 assert (p['dates'][i+1]==tab.entry).all() and (p['dates'][i+1+tab.H.to_numpy()]==tab.exit).all()
 ok=tab.gross.notna()
 np.testing.assert_allclose(((tab.open_end+tab.cash)/tab.open_t1-1)[ok]*10000,tab.gross[ok])
 for key,w in tab.groupby(KEY):
  pick=select(w)[0]
  assert (pick.sum(0)==w.sid.nunique()*10).all()
def test_holm():
 a=get('history_contrast').query("period=='all'")
 g=a[a.pair=='CP-MP'];s=a[a.pair!='CP-MP']
 assert (len(g),len(s))==(12,108)
 np.testing.assert_allclose(g.holm,holm(g.p))
 np.testing.assert_allclose(s.holm_other,holm(s.p))
 assert g.holm.min()>.05 and (s.holm_other<.05).sum()==1
 np.testing.assert_allclose(a.gross-a.cost,a['mean'],atol=1.e-6)
@pytest.mark.parametrize('prefix',['history','new','corrected','repaired'])
def test_accounting(prefix):
 t=priv(prefix+'_tickets');x=priv(prefix+'_daily')
 np.testing.assert_allclose(t.gross-t.fee-t.variable,t.net,equal_nan=True)
 np.testing.assert_allclose(.5*(t.buy+t.sell)*t.flex,t.variable,equal_nan=True)
 assert t.groupby(I+['method']).size().eq(10).all()
 assert x.net.notna().equals(x.ok)
 u=x.pivot(index=I,columns='method',values='net')
 v=(u.CP-u.MP).groupby(KEY).agg(['mean','count']).sort_index()
 y=get(prefix+'_contrast').query("period=='all' & pair=='CP-MP'").set_index(KEY).sort_index()
 np.testing.assert_allclose(v['mean'],y['mean'],atol=1.e-6)
 np.testing.assert_array_equal(v['count'],y.n)
def test_recovery():
 x=priv('intraday18')
 assert len(x)==287 and x.accepted.sum()==37 and x.original_missing.sum()==280
 assert (x.loc[x.accepted,'prior']>=2).all() and x.loc[x.accepted,'quality'].all()
 for m in ['EU','TR']:
  w=priv(m+'_new');q=priv(m+'_repaired')
  pd.testing.assert_frame_equal(q[w.gross.notna()],w[w.gross.notna()])
  assert w.date.max()<pd.Timestamp('2026-12-18')
  assert q.gross.notna().sum()>w.gross.notna().sum()
 pd.testing.assert_frame_equal(get('new_contrast'),get('repaired_contrast'))
def test_identity_cash():
 a=get('identity');assert a.exact.to_list()==[1967,24,0,0]
 assert priv('xesc/EU_source').state.eq('ok').all()
 a=get('second_source').iloc[0]
 assert a.n==a.expected==3856 and a.over_50bp==0 and a.cash_alert==70
 assert priv('USA_source').state.ne('ok').sum()==5
 x=priv('USA_new');q=priv('epi/USA_new')
 assert x[I+['asset']].equals(q[I+['asset']])
 assert q[q.date<'2026-12-09'][['mom63','mix_resid','flex']].equals(x[x.date<'2026-12-09'][['mom63','mix_resid','flex']])
 k=(q.asset=='EPI')&(q.entry<'2026-12-09')&(q.exit>='2026-12-09')
 assert k.any()
 np.testing.assert_allclose(q.cash-x.cash,k.astype(float)*1.2122,atol=1.e-10)
def test_quotes():
 assert len(get('eu_sources'))==24 and get('eu_sources').valid.all()
 for m in MARKETS:
  b=get(m+'_coverage')
  v=priv(m+'_match')
  assert v.adv.min()>=1.e6 and (v.date<pd.to_datetime(v.day)).all()
  assert (b.observed<=b.eligible).all() and (b.depth<=b.observed).all()
  if m=='USA':assert b[b.slot=='09:30:00'].observed.eq(0).all()
  else:assert b[b.venue.eq('XETA-CLOB')&(b.slot<'09:04')].observed.eq(0).all()
 z=priv('quote_predictions')
 for g,v in z.groupby(['market','venue']):
  s=get('spread_test').query("subset=='all'").set_index(['market','venue']).loc[g]
  assert s.test==v.measured.count() and s.train>=10
  for k in ['ar','flat','ridge']:np.testing.assert_allclose((v[k]-v.measured).abs().mean(),s[k+'_mae'])
def test_attribution():
 a=priv('attribution')
 for k in ['held','selected','first']:np.testing.assert_allclose(a[k+'_center'],a[k+'_peer']+a[k+'_inside'],atol=1.e-9)
 x=a.merge(priv('history_signal'),on=I,validate='1:1')
 for k,j in [('score','C'),('order','C_order'),('selected','select_C'),('held','select_CP')]:np.testing.assert_allclose(x[k],x[j],atol=1.e-9,equal_nan=True)
def test_summary():
 x=get('Alfy_01K')
 y=pd.DataFrame(json.loads((R/'Alfy_01K.json').read_text()))
 pd.testing.assert_frame_equal(x,y,check_dtype=False,atol=1.e-6)
 assert len(x)==12 and x.adv21_min.eq(1000000).all()
 assert not (x.allow_02|x.allow_03).any()
