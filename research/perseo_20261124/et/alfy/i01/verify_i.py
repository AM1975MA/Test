from core_i import *
from screen_i import EXTRA
import pytest
def tab(n):return pd.read_csv(R/(n+'.csv'))
def test_random():
 ready()
 assert tab('noise').p.min()>.05 and len(tab('noise'))==62 and pd.read_parquet(P/'random.parquet').positive_control.min()>0
def test_gates():
 x=json.loads((R/'gate01I.json').read_text())
 assert not x['allow_02'] and not x['allow_03'] and x['certified']==0 and x['adv21']==1000000
 assert sum(len(a) for a in x['controls'].values())==12
def test_folds():
 for k,n in [('folds',144),('refit_folds',48),('screen_folds',48)]:
  a=tab(k)
  assert len(a)==n and (a.max_label+a.H<a.first_test).all() and (a.last_fit+1+a.H==a.max_label).all()
  assert (a.last_test-a.first_test==a.H*(a.scheduled-1)).all()
 a=tab('integrity')
 assert len(a)==16 and (a.min_embargo>=a.H).all() and (a.after_clones<=a.members_across_schedules).all()
def test_replay():
 a=pd.concat([tab(m+'_replay') for m in M])
 assert len(a)==13 and a.verified.all() and a.identical.all()
 assert (a.sha256==a.old_sha256).all()
def test_ref():
 a=tab('reference').merge(pd.read_csv(P/'previous.csv'),on=KEY,validate='1:1')
 assert len(a)==12
 for k in ['n','edge','n_ohlc8','net_edge','n_mom_cost','complete','net_vs_momentum','variable_cost']:
  np.testing.assert_allclose(a[k+'_x'],a[k+'_y'],atol=1.e-9)
def test_inference():
 a=tab('reference');b=tab('alternatives')
 assert len(a)==12 and len(b)==180 and set(b.variant)==set(ALT)
 for raw,adj in [(a.paid_p,a.paid_holm),(a.mom_p,a.mom_holm),(b.p,b.p_holm)]:
  np.testing.assert_allclose(holm(raw),adj,atol=1.e-11,equal_nan=True)
def test_classification():
 from labels_i import label
 assert label('Goldman Sachs European Bond ETF')=='bonds' and label('Gold Miners')=='gold'
 assert label('Golden Dragon China')!='gold' and label('ex Energy')!='energy'
 assert label('Bitcoin miners')=='blockchain' and label('Semiconductor')=='semis'
def test_bars():
 a=pd.read_parquet(P/'bar_audit.parquet')
 q=a[a.verified]
 assert not a.duplicated(['ticker','date']).any() and a.ticker.nunique()==18
 assert ((q.begin/q.open_day-1).abs()<=.005).all() and ((q['last']/q.close_day-1).abs()<=.005).all()
 assert q.within.all() and q.vol.gt(0).all()
 assert len(tab('units_exit'))==6
def test_regression():
 assert len(EXTRA)==len(set(EXTRA))==len(tab('review'))==17 and tab('review').n_weekly_R.sum()==37
 b=tab('screen_paired')
 assert len(b)==68
 np.testing.assert_allclose(b.delta,b.direct-b.benchmark,atol=1.e-9)
 x=tab('usa_bridge')
 np.testing.assert_allclose(x.vs_mom_net,x.vs_mom_covered-x.spread_gap,atol=1.e-9)
@pytest.mark.parametrize('which',['','screen_'])
def test_accounting(which):
 s=tab(which+'reference')
 q=tab(which+'comparison')
 assert len(q)==17*len(s)
 np.testing.assert_allclose(q.net_edge,q.covered_edge-q.spread-20,atol=1.e-9,equal_nan=True)
 np.testing.assert_allclose(q.net_10k,q.net_edge+20-2*q.K,atol=1.e-9,equal_nan=True)
 assert (q.covered<=q.complete).all() and (q.complete<=q.formed).all() and (q.relaxed>=q.complete).all()
 a=tab(which+'themes').groupby(KEY)[['share','pre','cost','post']].sum()
 np.testing.assert_allclose(a.share,1,atol=1.e-9)
 np.testing.assert_allclose(a[['pre','cost','post']],s.set_index(KEY).sort_index()[['covered_edge','variable_cost','net_edge']],atol=1.e-9)
 d=pd.read_parquet(P/(which+'daily.parquet'))
 assert not d.duplicated(I+['variant']).any()
 assert (d.available==(d.obs.eq(d.K)&(d.ncov>=np.ceil(.8*d.K)))).all()
 y=d[d.available].groupby(KEY+['variant']).net_edge.mean()
 np.testing.assert_allclose(y,q.set_index(KEY+['variant']).loc[y.index,'net_edge'],atol=1.e-9)
@pytest.mark.parametrize('which',['','screen_'])
def test_diagnostics(which):
 t=tab(which+'signal')
 for k in NEUT:
  np.testing.assert_allclose(t['within_'+k]+t['between_'+k],t['mean'],atol=1.e-10)
 y=tab(which+'fees')
 s=tab(which+'reference').merge(y[(y.fee_per_side==10)&(y.scale==1)],on=KEY,validate='1:1')
 np.testing.assert_allclose(s.net,s.net_edge,atol=1.e-10)
 assert len(tab(which+'deciles'))==10*len(t)
@pytest.mark.parametrize('m',M+['screen'])
def test_source(m):
 z=pd.read_parquet(P/(m+'_scores.parquet'))
 assert not z.duplicated(I+['asset']).any()
 assert (z.known<=z.date).all() and (z.date<z.entry).all() and (z.exit<=z.maturity).all()
 assert z.adv21.min()>=1.e6 and z.adv_diff.max()<1.e-7 and not z.risk.any()
 assert not z.asset.isin(['FFR','FRAK','BTF','WBND']).any()
 if m=='screen':assert not z.asset.isin(EXTRA).any()
 if m in ['TR','EU']:assert z.age.between(32,100).all() and z.mid_bp.isna().all()
 valid=z.gross.notna()&~z.early
 assert z.loc[valid,'gap_max'].max()<.5
 for col,kind in [('gross','open'),('close_bp','close'),('mid_bp','mid')]:
  r=((z[kind+'_end']+z.cash)/z[kind+'_t1']-1)*1e4
  np.testing.assert_allclose(r[valid],z.loc[valid,col],atol=1.e-7,equal_nan=True)
 assert z.close_bp[~valid].isna().all() and z.mid_bp[~valid].isna().all()
 np.testing.assert_allclose(z.gross-z.spread_bps-20,z.paid,atol=1.e-8,equal_nan=True)
 g=z.groupby(['view','H','sid'],sort=True)
 assert g.used.nunique().max()==1 and g.original.min().min()==1 and (g.original.max()==g.size()).all()
 for index,key in enumerate(g.indices):
  if index%31:continue
  q=z.iloc[g.indices[key]]
  args=[q[k].to_numpy() for k in ['mix_resid','theme','sd21','cluster_id','mom63']]
  for k,o in order(*args).items():np.testing.assert_array_equal(o,q[k])
  score=scores(*args[:4])
  np.testing.assert_allclose(score['joint']@rankdata(args[2]),0,atol=1.e-6)
def test_final():
 a=tab('Alfy_01I')
 assert len(a)==272 and not a.duplicated(KEY+['panel','variant']).any()
 assert a.ADV21.eq(1000000).all()
 assert a.extended_net_vs_mom.notna().equals(a.variant.eq('original'))
 assert (a.panel.eq('screen')<=a.market.eq('USA')).all()
 assert not a.authorized.any()
 assert len(json.loads((R/'Alfy_01I.json').read_text()))==len(a)
def test_extended_cost():
 m=tab('missing_cost')
 assert (m.missing==m.has_cash).all() and (m.missing_alt==0).all() and m.max_window.max()<=42
 f=tab('flex')
 assert (f.compared==f.old_n+f.unlocked).all()
 np.testing.assert_allclose(f.net_vs_mom,f.gross_vs_mom-f.spread_gap,atol=1.e-7)
 e=f[f.period.eq('all')]
 assert len(e)==16 and (e.top_n>=e.compared).all()
def test_periods():
 a=tab('us_windows')
 b=a[a.variant.eq('original')&a.period.eq('2026')]
 np.testing.assert_allclose(b.gross*b.complete,b.gross_with_cost*b.covered+b.gross_uncovered*(b.complete-b.covered),atol=1.e-7)
 np.testing.assert_allclose(b.net,b.before_fee-b.relative_spread,atol=1.e-7)
 g=tab('us_2026').groupby(['panel','view']).net.sum()
 q=tab('flex_themes').groupby(['panel','view']).post.sum()
 np.testing.assert_allclose(g,b.set_index(['panel','view']).sort_index().net,atol=1.e-7)
 t=tab('flex')
 np.testing.assert_allclose(q,t[(t.market=='USA')&t.H.eq(5)&t.period.eq('2026')].set_index(['panel','view']).sort_index().net_vs_mom,atol=1.e-7)
