"""Independent checks for the delivery; no external source or network required."""
from pathlib import Path
import numpy as np,pandas as pd,json,hashlib,pytest
from scipy.stats import t as student
R=Path('results')
P=Path('private')
def tab(n):return pd.read_csv(R/(n+'.csv'))
def sha(n):return hashlib.sha256(Path(n).read_bytes()).hexdigest()
M=['market','view','H']
S=M+['adv']
I=S+['sid']
x=pd.read_parquet(P/'tickets.parquet')
y=x[x.model].copy()
a=tab('primary')
b=tab('summary')
u=tab('sizes')
q=pd.read_parquet(P/'paired.parquet')
def test_gates():
    z=json.loads((R/'preflight.json').read_text())
    assert z['pass'] and z['source']==sha('shared_h.py') and z['noise']==sha(R/'noise.csv')
    g=json.loads((R/'G2_gate.json').read_text())
    assert g['allow_02']==g['allow_03']==False and g['noise_pass'] and g['release_checks']==24
    assert z['G2']==sha(R/'G2_gate.json')
    assert all(v!='PASS' for m in g['controls'].values() for v in m.values())
def test_noise():
    r=tab('noise');f=tab('noise_paths')
    assert len(f)==200 and len(r)==8 and (r.p>.05).all() and (r.holm>.05).all()
    assert f.oracle.min()>0 and f.groupby('H').seed.nunique().eq(100).all()
def test_sources():
    v=tab('ixlm_source')
    assert len(v)==83 and v.status.eq('ok').sum()==80
    assert len(v.sha256.unique())==83 and v['both'].sum()==163822
    t=pd.read_parquet(P/'ixlm.parquet')
    assert not t.duplicated(['period_end','asset']).any()
    assert t.loc[t.explicit,'ccy'].eq('EUR').all()
def test_timing():
    eu=x.market.ne('USA')
    assert (x.loc[eu,'date']-x.loc[eu,'month']).dt.days.between(32,100).all()
    assert (x.date<x.entry).all() and (x.entry<=x.exit).all() and (x.exit<=x.maturity).all()
    assert x.loc[~eu,['am','pm','xlm']].isna().all().all()
    assert x.loc[x.month.between('2021-09-30','2021-11-30'),['am','pm']].isna().all().all()
    assert x.close.gt(0).all() and x.loc[x.gross.notna(),'entry_px'].gt(0).all()
def test_admission():
    assert not x.duplicated(I+['asset']).any()
    assert x.adv21.ge(x.adv).all() and x.loc[x.restricted,'liquid'].all()
    for c in ['model','mom']:assert x.groupby(I)[c].sum().eq(10).all()
    assert not x.asset.isin(['FFR','BTF','WBND','FRAK']).any()
    assert x.loc[x.used,'observed'].ge(.8*x.loc[x.used,'breadth']).all()
    np.testing.assert_allclose(x.gross,x.fwd*1e4,equal_nan=True)
def test_ranks():
    # The union of the three sets must reproduce the individual ranking.
    for field,used in [('mix_resid','model'),('mom63','mom')]:
        v=x.groupby(I)[field].rank(ascending=False,method='first').le(10)
        assert v.equals(x[used])
    v=x.mix_resid.where(x.liquid).groupby([x[k] for k in I]).rank(ascending=False,method='first').le(10)
    assert v.equals(x.restricted)
def test_measure():
    s=tab('rank_ic')
    w=s[s.scope=='all'].merge(b,on=S,suffixes=['_rec',''],validate='1:1')
    np.testing.assert_allclose(w.rank_ic_rec,w.rank_ic,atol=1.e-10)
    assert len(w)==24 and (w.dates==w.n).all()
    assert len(b)==24 and (b.complete<=b.n).all()
def test_rollups():
    z=y[y.used].copy()
    z=z[z.groupby(I).gross.transform('count')==10]
    v=z.groupby(I).agg(top=('gross','mean'),base=('base','first'),low=('liquid','sum'))
    val=b.set_index(S).sort_index()
    np.testing.assert_allclose(val.edge,(v.top-v.base).groupby(level=S).mean())
    np.testing.assert_allclose(val.mean_low,10-v.low.groupby(level=S).mean(),atol=1.e-12)
def test_pairs():
    z=y[y.used].copy()
    z['costed']=z.gross-z.spread_bps-20
    t=z.groupby(I).agg(net=('costed','mean'),n=('gross','count'),k=('costed','count'))
    valid=t[(t.n==10)&(t.k>=8)].net.unstack('adv').dropna()
    delta=valid[500000]-valid[1000000]
    target=q[(q.question=='threshold')&(q.test=='ohlc8')].set_index(M+['sid']).delta
    pd.testing.assert_series_equal(delta.sort_index(),target.sort_index(),check_names=False,atol=1.e-9)
def test_stat():
    assert len(a)==36 and a.groupby('family').size().eq(12).all()
    grouped=q.groupby(M+['question','test'])
    for row in a.itertuples():
        s=grouped.get_group((row.market,row.view,row.H,row.question,row.test)).sort_values('sid').delta.to_numpy()
        n=len(s);assert n==row.n
        z=s-s.mean()
        vh=np.dot(np.correlate(z,z,'full')[n-1:n+3],[1,1.5,1,.5])/(n*(n-1))
        np.testing.assert_allclose([s.mean(),np.sqrt(vh),2*student.sf(abs(s.mean()/np.sqrt(vh)),n-1)],[row.bp,row.se,row.p],atol=1.e-10)
        np.testing.assert_allclose(np.sort(s)[:-3].mean(),row.trim3)
    for _,v in a.groupby('family'):
        h=v.sort_values('p')
        np.testing.assert_allclose(np.minimum(1,np.maximum.accumulate(h.p.values*np.arange(12,0,-1))),h.p_holm)
def test_costs():
    assert len(u)==144
    assert u[['size','adv']].gt(0).all().all()
    np.testing.assert_allclose(u.fee_bp,20000/u['size'])
    np.testing.assert_allclose(u.cost+u.margin,u.gross_edge)
    np.testing.assert_allclose(u.fee2_margin,u.margin-u.fee_bp)
    np.testing.assert_allclose(u.flat15-u.flat30,30.)
    assert (u.vol50<=u.vol10).all() and (u.vol10<=u.margin).all()
    assert (u.max_adv_pct<=100*u['size']/u.adv+1.e-8).all()
    assert u.integer_use.between(0,1).all()
    assert u.coverage.between(0,1).all() and u.floor_fraction.between(0,1).all()
    v=u[u['size']==1000].merge(b,on=S)
    np.testing.assert_allclose(v.margin,v.net_edge)
    assert v.n_ohlc.equals(v.n_ohlc8)
def test_fixed():
    s=tab('sized_pair')
    assert len(s)==72
    v=s.merge(a[a.family=='threshold_OHLC'],on=M,validate='m:1')
    np.testing.assert_allclose(v.delta_costed,v.bp,atol=1.e-9)
    assert (v.dates==v.n).all()
def test_coverage():
    v=tab('timing')
    r=v[v.scope=='all'].set_index(S).sort_index()
    t=y.dropna(subset=['am','pm'])
    np.testing.assert_allclose(r.pairs,t.groupby(S).size())
    k=t.groupby(I)[['am','pm']].mean()
    np.testing.assert_allclose(r.avg_diff,(k.am-k.pm).groupby(level=S).mean())
def test_contribution():
    v=pd.read_parquet(P/'attribution.parquet')
    z=v.groupby(M+['sid']).agg(c=('contrib','sum'),d=('delta','first'))
    np.testing.assert_allclose(z.c,z.d,atol=1.e-9)
    s=pd.read_csv(P/'instruments.csv')
    np.testing.assert_allclose(s.groupby(S).contrib_bp.sum(),b.set_index(S).sort_index().edge)
    assert s.selected.sum()==len(y)
def test_focus():
    v=pd.read_parquet(P/'focus_candidates.parquet')
    assert not v[v.exclude>0].asset.eq('IE00BMDKNW35').any()
    assert not v[v.exclude==2].asset.eq('IE00BGBN6P67').any()
    assert v.groupby(I+['exclude']).size().eq(10).all()
    f=tab('focus')
    k=v[v.used].groupby(I+['exclude']).agg(n=('gross','count'),net=('costed','mean'),k=('costed','count'))
    u=k[(k.n==10)&(k.k>=8)].net.unstack('adv').dropna()
    g=(u[500000]-u[1000000]).unstack('exclude')
    for count in (1,2):
        j=g[[0,count]].dropna().groupby(level=M)
        h=f[(f.excluded==count)&(f.test=='ohlc8')].set_index(M).sort_index()
        assert (h.n==j.size()).all()
        np.testing.assert_allclose(h.reranked,j.mean()[count])
        np.testing.assert_allclose(h.original,j.mean()[0])
def test_private_scope():
    assert not any(c in x for c in ['weights','approved_for_model','NAV','CAGR','portfolio'])
    assert len(pd.read_json(R/'summary.json'))==len(b)
    assert len(pd.read_json(R/'sizes.json'))==len(u)
