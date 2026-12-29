"""Self-contained checks of frozen outputs. No source panel, services or sklearn needed."""
from pathlib import Path
import numpy as np
import pandas as pd
import pytest,json,hashlib
P=Path('private')
R=Path('results')
def read(name):return json.loads((R/(name+'.json')).read_text())
def csv(n):return pd.read_csv(R/(n+'.csv'))
def test_noise():
    j=read('noise_gate')
    assert j['pass'] and j['replicas']==100 and j['tests']==28
    assert len(csv('seeds'))==1600 and csv('noise').p_holm.min()>.05
    for f,sha in j['hashes'].items():assert hashlib.sha256(Path(f).read_bytes()).hexdigest()==sha
def test_official():
    assert not csv('signal').official.any()
    assert all(v['strict']==0 for v in read('panels')['panels'].values())
    assert csv('stability').strict.eq(0).all()
def test_embargo():
    a=csv('folds')
    assert (a.max_label+a.H<a.first_test).all() and (a.train_n>=5).all()
    assert (a.last_fit+1+a.H==a.max_label).all()
    assert (a.last_test-a.first_test==(a.scheduled-1)*a.H).all()
def test_us_issues():
    q=pd.read_csv(P/'changed_labels.csv')
    assert len(q)==10 and set(q.asset)=={'MBS','CARY','IBDQ'}
    assert q.fwd_F2.abs().max()<.02 and q.fwd_F1.max()>5.9
    assert q._merge.eq('both').all()
    v=pd.read_csv(P/'final_payments.csv')
    assert v.key.nunique()==43 and np.isclose(v.official_settlement,v.research_amount).all()
    z=pd.read_csv(P/'basis_snapshots.csv')
    assert z.groupby(['ticker','date']).snapshot.nunique().min()>=2
    assert z.groupby(['ticker','date']).open.nunique().max()==1
def test_smh():
    j=read('diagnostics')['split']
    assert j['smh_difference']==72000 and j['smh_threshold_flips']==0 and not j['qqqh_verified_first_volume']
    assert j['smh_max_error_new']<.02<j['smh_max_error_old']
    assert sum(k['retained'] for k in j['pre'].values())==0
def test_xetra():
    a=pd.read_csv(P/'xetra_review.csv')
    assert a['isin'].is_unique and not a.certified.any()
    assert a.displayed_volume.eq(0).all()
    assert read('diagnostics')['europe']['sample_full_history']==0
def test_omitted():
    a=pd.read_parquet(P/'exposure.parquet')
    b=a[a.outside&a.candidate]
    assert b.SERIES_ID.nunique()==15 and b.active253.all() and b.adv21.ge(1e6).all()
    assert a.date.lt(a.month).all()
    assert not b.name_risk.any() and not b.review_identity.any()
def test_pairing():
    a=csv('signal')
    assert len(a)==84 and a.duplicated(['market','view','H','model','target']).sum()==0
    assert not a.robust.any()
    assert (a.t.gt(2)&a.delta.gt(0)).equals(a.nominal)
    assert a.p_delta_holm.min()>.05
    assert a.model.ne('mom63').sum()==72
    for field in ['p','p_delta']:
        b=a[a.model!='mom63'].sort_values(field)
        assert np.allclose(b[field+'_holm'],np.minimum(1,np.maximum.accumulate(b[field].to_numpy()*np.arange(72,0,-1))))
@pytest.mark.parametrize('market',['TR','USA','EU'])
def test_universe(market):
    a=pd.read_parquet(P/(market+'_members.parquet'))
    assert a.adv21.ge(1e6).all() and not a.duplicated(['view','sid','asset']).any()
    g=a.groupby(['view','sid','cluster'],observed=True)
    assert g.keep.sum().eq(1).all()
    np.testing.assert_allclose(a[a.keep].set_index(['view','sid','cluster']).adv21.sort_index(),g.adv21.max().sort_index())
    x=pd.read_parquet(P/(market+'_features.parquet'))
    y=pd.read_parquet(P/(market+'_outcomes.parquet'))
    assert not x.approved_for_model.any() and not y.approved_for_model.any()
    assert np.isfinite(x.iloc[:,:16]).all().all() and not x.duplicated(['asset','sid','view']).any()
    assert (y.exit<=y.maturity).all() and (y.entry<=y.exit).all()
    z=y.merge(x[['sid','view','asset','sd21','date']],on=['sid','view','asset'],validate='m:1')
    assert len(z)==len(y) and (z.date<z.entry).all()
    assert np.allclose(z.fwd/(np.sqrt(z.H)*z.sd21),z.y_vol,equal_nan=True)
    assert x.spread_bps.dropna().ge(0).all() and (x.cost_1x_bps.dropna()>=5).all()
    assert np.allclose(x.cost_1x_bps,x.spread_bps/2+5,equal_nan=True)
@pytest.mark.parametrize('market',['TR','USA','EU'])
@pytest.mark.parametrize('view',['RESEARCH','STRESS'])
@pytest.mark.parametrize('h',[5,21])
def test_scores(market,view,h):
    a=pd.read_parquet(P/f'{market}_{view}_{h}_scores.parquet')
    ic=pd.read_parquet(P/'ic.parquet')
    b=ic[(ic.market==market)&(ic.H==h)&(ic.view==view)].set_index('sid')
    assert (np.diff(a.sid.unique())==h).all()
    c=a[a.used&a.fwd.notna()]
    assert len(b)==c.sid.nunique()
    # Independent Spearman computation with pandas group ranks, ties averaged.
    f=csv('signal')
    f=f[(f.market==market)&(f.H==h)&(f.view==view)]
    fields=b.columns[-7:].tolist()
    ranks=c.groupby('sid')[fields+['fwd']].rank(method='average')
    ranks-=ranks.groupby(c.sid).transform('mean')
    den=ranks.pow(2).groupby(c.sid).sum().pow(.5)
    cor=ranks[fields].mul(ranks.fwd,axis=0).groupby(c.sid).sum().div(den[fields]).div(den.fwd,axis=0).fillna(0)
    np.testing.assert_allclose(cor[fields],b[fields],atol=1e-10)
    np.testing.assert_allclose(cor[fields].mean(),f.rank_ic,atol=1e-10)
    np.testing.assert_allclose(cor[fields].gt(0).mean(),f.hit,atol=1e-10)
    assert np.all((b.observed/b.n>=.8)&(b.observed>=10))
