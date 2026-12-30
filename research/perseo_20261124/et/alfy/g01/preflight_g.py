import pytest,numpy as np,pandas as pd
from panel_g import calendar,lag_flags,LEVELS,roll,views,euro_filter
from src.universe import winners
from src.validation import folds
from src.noise import simulate
from src.pipeline import panel,section,outcomes
from build_f import label
from models import score,holm
from noise_g import prereq
from run_g import pair

def test_controls():
    prereq()
    assert len(LEVELS)==5 and min(LEVELS)==100000 and max(LEVELS)==5000000
@pytest.mark.parametrize('level',LEVELS)
def test_gate_and_past(level):
    x=np.arange(360,dtype=float)[:,None]+np.array([level-32,level,level-21])[None,:]
    adv=roll(x,21)
    z=dict(adv=adv,check_adv=adv,ready=np.ones_like(x,bool),stress=np.ones_like(x,bool))
    allowed=pair(z,level)['ready']
    assert not allowed[:20].any()
    assert allowed[42,0] and not allowed[41,0]
    x[250:]=np.nan
    alt=roll(x,21)
    assert np.array_equal(allowed[:250],pair(dict(z,check_adv=alt),level)['ready'][:250])
    assert not pair(dict(z,check_adv=alt),level)['ready'][250:].any()
    x[30,1]=np.nan
    assert np.isnan(roll(x,21)[30:51,1]).all()
@pytest.mark.parametrize('h',[5,21])
def test_training(h):
    for usa in [True,False]:
        for f,t in folds(h,len(calendar(usa))):
            assert f[-1]+1+2*h<t[0] and np.all(np.diff(f)==h) and np.all(np.diff(t)==h)
    u=panel(simulate(322,600,26))
    a=u[0]
    p={**a,'kill':np.zeros_like(a['ok']),'end_px':np.full(a['close'].shape,np.nan),'d':np.arange(600),
       'clean':a['ok'].copy(),'valid':a['ok'].copy(),'feat':u[1]}
    s=section(u,510)
    y=label(p,510,h,s['ix'],s['B'])
    np.testing.assert_allclose(np.column_stack(y[:3]),outcomes(u,510,h,s),atol=1e-12)
def test_training_invariance():
    rng=np.random.default_rng(42)
    rows={i:(rng.normal(size=(64,8)),rng.normal(size=(64,3)),rng.random(64)) for i in range(10)}
    a=score(rows,list(range(7)),[8,9])
    rows[8][1][:]=np.nan
    rows[9][0][:]=1e8
    b=score(rows,list(range(7)),[8,9])
    np.testing.assert_array_equal(a[8],b[8])
def test_book_lag():
    d=calendar(False)
    k=pd.Index(['DE0005933931','missing'])
    a=euro_filter(d,k)
    assert not a[:,1].any() and not a[d<'2020-02-01'].any() and a[:,0].any()
    assert np.array_equal(a[:909],euro_filter(d[:909],k))
def test_clone_bridge():
    # A thin intermediate market can connect two otherwise distinct clusters.
    ang=np.array([0,.14,.28])
    t=np.arange(63)*2*np.pi/63
    y=np.cos(t[:,None]+ang)
    a=np.array([5e6,100000,2e6])
    assert winners(y,a,a>=1e5,np.arange(3))[0].tolist()==[0]
    assert winners(y,a,a>=1e6,np.arange(3))[0].tolist()==[0,2]
def test_windows():
    a=np.zeros((600,2),bool)
    a[300,1]=1
    assert np.array_equal(np.flatnonzero(lag_flags(a,253)[:,1]),np.arange(300,553))
    np.testing.assert_allclose(holm([.02,.01,.9],4),[.06,.04,1.])
