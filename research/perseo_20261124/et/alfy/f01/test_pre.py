from build_f import *
import pytest
from models import score,holm
from src.noise import simulate
from src.pipeline import panel,section,outcomes
from src.gates import require
def test_gates():
    green()
    assert not json.loads(Path('../e01/results/gate01E.json').read_text())['allow_02']
    assert json.loads((R/'noise_gate.json').read_text())['tests']==28
def test_masks():
    a=np.zeros((600,2),bool)
    a[300,1]=1
    assert np.array_equal(np.flatnonzero(lag_flags(a,253)[:,1]),np.arange(300,553))
    assert np.array_equal(lag_flags(a,253)[:300],lag_flags(a[:300],253))
def test_lag_name():
    d=calendar(False)
    k=pd.Index(['DE0005933931','missing'])
    a=euro_filter(d,k)
    assert not a[:,1].any() and not a[d<'2020-02-01'].any() and a[:,0].any()
    assert np.array_equal(a[:909],euro_filter(d[:909],k))
def trial():
    u=panel(simulate(322,600,26))
    a=u[0]
    p={**a,'kill':np.zeros_like(a['ok']),'end_px':np.full(a['close'].shape,np.nan),'d':np.arange(600),
       'clean':a['ok'].copy(),'valid':a['ok'].copy(),'feat':u[1]}
    return u,p,section(u,510)
@pytest.mark.parametrize('h',[5,21])
def test_match_00(h):
    u,p,s=trial()
    full=label(p,510,h,s['ix'],s['B'])
    np.testing.assert_allclose(np.column_stack(full[:3]),outcomes(u,510,h,s),atol=1e-12)
def test_missing():
    u,p,s=trial()
    k=s['ix']
    B=s['B'].copy()
    p['valid'][511,k[0]]=False
    a,b,c,dead,ix=label(p,510,21,k,s['B'])
    assert np.isnan(a[0]) and np.isfinite(c[1:]).all()
    np.testing.assert_array_equal(s['B'],B)
    np.testing.assert_allclose(B[1:].T@c[1:],0,atol=1e-12)
    p['valid'][511,k[:10]]=False
    assert np.isnan(label(p,510,21,k,B)[2]).all()
def test_terminal():
    u,p,s=trial()
    k=s['ix']
    p['kill'][516,k[:2]]=True
    p['end_px'][516,k[0]]=87
    p['div'][511,k[0]]=5
    p['div'][516,k[0]]=2
    p['div'][517,k[0]]=6
    r=label(p,510,21,k,s['B'])[0]
    assert np.isclose(r[0],89/p['open'][511,k[0]]-1) and np.isnan(r[1])
def test_no_peek():
    rng=np.random.default_rng(42)
    rows={i:(rng.normal(size=(64,8)),rng.normal(size=(64,3)),rng.random(64)) for i in range(10)}
    a=score(rows,list(range(7)),[8,9])
    rows[8][1][:]=np.nan
    rows[9][0][:]=1e8
    b=score(rows,list(range(7)),[8,9])
    np.testing.assert_array_equal(a[8],b[8])
def test_adjustment():
    np.testing.assert_allclose(holm([.02,.01,.9],4),[.06,.04,1.])
@pytest.mark.parametrize('m',['USA','TR','EU'])
def test_observations(m):
    a=pd.read_parquet(P/(m+'_features.parquet'))
    b=pd.read_parquet(P/(m+'_outcomes.parquet'))
    d=calendar(m=='USA')
    assert not a.duplicated(['view','asset','sid']).any()
    assert not b.duplicated(['view','asset','sid','H']).any()
    assert not (a.approved_for_model.any() or b.approved_for_model.any())
    assert a.adv21.ge(MIN).all() and (a.sd21>0).all()
    assert np.all(d[b.sid+1]==b.entry) and np.all(d[b.sid+1+b.H]==b.maturity)
    assert (b.exit<=b.maturity).all() and (b.exit>=b.entry).all()
    assert np.isfinite(a.iloc[:,:16].to_numpy()).all()
    assert np.allclose(a.mom5,-a.rev5)
    assert np.allclose(a.cost_1x_bps*3,a.cost_3x_bps,equal_nan=True)
    assert np.isfinite(a.spread_bps.dropna()).all()
    u=pd.read_parquet(P/(m+'_members.parquet'))
    assert u.keep.sum()==len(a)
    k=u.groupby(['view','sid','cluster'],observed=True).adv21.max()
    np.testing.assert_allclose(u[u.keep].set_index(['view','sid','cluster']).adv21.sort_index(),k.sort_index())

def test_corrections():
    a=pd.read_parquet(P/'USA_outcomes.parquet')
    z=a[(a.asset.isin(['MBS','CARY']))&(a.exit>='2026-10-12')]
    assert len(z)==6 and z.fwd.abs().lt(.2).all()
    q=a[a.asset.eq('IBDQ')&a.entry.eq('2025-12-08')]
    assert len(q) and np.allclose(q.fwd,25.14/25.11-1)
    f=pd.read_csv(P/'final_payments.csv')
    assert len(f)==43 and np.allclose(f.official_settlement,f.research_amount)
    b=pd.read_csv(P/'price_basis.csv')
    assert len(b)==12 and b.ticker.nunique()==3
