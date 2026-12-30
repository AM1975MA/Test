"""Independent checks for the saved experiment. No external market data required."""
from pathlib import Path
import pandas as pd,numpy as np,pytest,json,hashlib
from scipy.stats import t as student
P=Path('private')
R=Path('results')
KEY=['market','view','H','adv']
B=1000000
def read(n):return pd.read_csv(R/(n+'.csv'))
def verify_holm(frame,raw,corrected,n):
    r=frame.sort_values(raw)
    assert len(r)==n
    np.testing.assert_allclose(r[corrected],np.minimum(1,np.maximum.accumulate(r[raw].fillna(1)*np.arange(n,0,-1))),atol=1e-10)
def test_noise():
    a=read('noise')
    verify_holm(a,'p','p_holm',140)
    assert a.p_holm.min()>.05 and len(read('seeds'))==8000
    q=json.loads((R/'noise_gate.json').read_text())
    assert q['pass']
    for name,d in q['hashes'].items():
        if name.startswith('../'):name='frozen/models.py'
        assert hashlib.sha256(Path(name).read_bytes()).hexdigest()==d
def test_sources():
    a=read('input_status')
    assert set(a[a.status!='OK'].key)=={'dltidx'} and len(a)==500
    assert a.key.str.startswith('book_').sum()==83
    assert a.key.str.startswith('DLTINS').sum()==57
    assert a.key.str.startswith('FULINS').sum()==359
    idx=json.loads((R/'index.json').read_text())
    assert idx['same_windows'] and idx['files']==57 and idx['old']!=idx['new']
    for k in ['xeta','db']:
        name=P/(k+'.parquet')
        assert hashlib.sha256(name.read_bytes()).hexdigest()==read('reference_checks').set_index('source').loc[k,'sha256']
    b=pd.read_parquet(P/'xlm.parquet')
    assert not b.duplicated(['period_end','asset']).any() and b.xlm.gt(0).all()
    assert b.period_end.nunique()==80
def test_counts():
    d=read('comparison')
    assert len(d)==60 and len(d.drop_duplicates(KEY))==60 and not d.official.any()
    assert sorted(d.adv.unique())==[100000,250000,500000,B,5000000]
    assert (d.n==d.scored).all()
    assert (d.sched==d.scored+d.no_label+d.train_skip+d.breadth_skip).all()
    z=read('signal')
    assert len(z)==420 and z.score.eq('mom63').sum()==60 and not z.official.any()
    s=pd.read_json(R/'signal.json')
    np.testing.assert_allclose(z.rank_ic,s.rank_ic,atol=1e-9)
    assert (d.loc[d.adv==B,'jaccard']==1).all()
    assert d['hit'].between(0,1).all()
def test_benchmark():
    z=read('impact')
    assert len(z)==84 and z[z.market.ne('USA')].impact.abs().max()<1e-10
    assert len(read('replication'))==21 and read('replication').equivalent.all()
    a=read('F2_signal')
    a['score']=np.where(a.model.eq('mom63'),'mom63',a.model+'_'+a.target)
    x=pd.read_parquet(P/'F2_ic.parquet').groupby(KEY[:3])[list(a.score.unique())].agg('mean')
    for row in a.itertuples():assert np.isclose(row.rank_ic,x.loc[(row.market,row.view,row.H),row.score])
    q=pd.read_csv(P/'USA_initial.csv')
    assert set(q.loc[q.gap.abs()>.5,'asset'])==set(['FRAK','WBND','BTF','FFR'])
    assert pd.read_csv(P/'USA_gaps.csv').gap.abs().max()<.5
    assert pd.read_csv(P/'EU_gaps.csv').gap.abs().max()<.5
def test_fold():
    a=read('folds')
    x=a[a.train_n>=5]
    assert (x.max_label+x.H<x.first_test).all()
    assert (x.max_label==x.last_fit+1+x.H).all()
    assert (x.last_test-x.first_test==(x.scheduled-1)*x.H).all()
def test_multiplicity():
    a=read('signal').query("score!='mom63'")
    for k in ['p','p_delta']:verify_holm(a,k,k+'_holm',360)
    a=read('paired').query("adv!=1000000")
    for k in ['p','common_p']:verify_holm(a,k,k+'_holm',48)
def test_cost():
    a=read('costs')
    assert len(a)==300
    assert a[a.market.eq('USA')].xlm_n.eq(0).all()
    assert a.xlm_n.le(a.rows).all() and a.spread_observations.le(a.rows).all()
    assert a.cost_1x_bp.dropna().ge(5).all()
    for k in [2,3]:
        np.testing.assert_allclose(a[f'cost_{k}x_bp'],k*a.cost_1x_bp,equal_nan=True)
    np.testing.assert_allclose(a.cost_1x_bp,a.median_spread_bp/2+5,equal_nan=True)
    np.testing.assert_allclose(a.coverage,a.spread_observations/a.rows,equal_nan=True)
    assert (a.median_participation_pct.dropna()<=1.00001).all()
    assert a.loc[a.subset.eq('top10'),'rows'].mod(10).eq(0).all()
    assert a.loc[a.adv.eq(B)&a.subset.eq('added'),'rows'].sum()==0
def test_daily():
    d=pd.read_parquet(P/'daily.parquet')
    assert not d.duplicated(KEY+['sid']).any()
    assert d.groupby(KEY[:3]+['sid']).size().eq(5).all()
    z=d.pivot(index=KEY[:3]+['sid'],columns='adv',values='pre')
    assert (np.diff(z.to_numpy(),axis=1)<=0).all()
    assert (d.pre>=d.post).all()
    assert (d.common<=d.post).all()
    k=d[d.status.eq('ok')]
    assert k.observed.ge(10).all() and (k.observed/k.n>=.8).all()
    q=d.groupby(KEY)[['pre','post']].median()
    pd.testing.assert_frame_equal(q,read('comparison').set_index(KEY)[['pre','post']].sort_index(),check_dtype=False)
def test_paired():
    ic=pd.read_parquet(P/'ic.parquet')
    s=read('paired')
    for row in s.itertuples():
        t=ic[(ic.market==row.market)&(ic.view==row.view)&(ic.H==row.H)]
        a=t.pivot(index='sid',columns='adv',values='mix_resid')
        diff=(a[row.adv]-a[B]).dropna()
        assert len(diff)==row.compared and np.isclose(diff.mean(),row.delta)
        if row.adv==B:continue
        n=len(diff)
        v=(diff-diff.mean()).values
        var=np.correlate(v,v,'full')[n-1:n+3]@np.array([1.,1.5,1.,.5])
        se=np.sqrt(var/n/(n-1))
        assert np.isclose(se,row.se) and np.isclose(row.t,diff.mean()/se)
        assert np.isclose(row.p,2*student.sf(abs(row.t),n-1))
@pytest.mark.parametrize('market',['TR','USA','EU'])
@pytest.mark.parametrize('level',[100000,250000,500000,B,5000000])
def test_reconstruct_ic(market,level):
    z=pd.read_parquet(P/str(level)/(market+'_validation.parquet'))
    assert z.adv21.ge(level).all()
    f=pd.read_parquet(P/(market+'_features.parquet'),columns=['asset','sid','date','sd21','adv21'])
    y=pd.read_parquet(P/str(level)/(market+'_outcomes.parquet'))
    assert not y.approved_for_model.any()
    assert not y.duplicated(['view','asset','sid','H']).any()
    assert (y.entry<=y.exit).all() and (y.exit<=y.maturity).all()
    if market=='USA':assert not y.asset.isin(['FFR','BTF','WBND','FRAK']).any()
    f.asset=f.asset.astype(str)
    y.asset=y.asset.astype(str)
    joined=y.merge(f,on=['asset','sid'],how='left',validate='m:1')
    assert (joined.date<joined.entry).all() and joined.adv21.ge(level).all()
    np.testing.assert_allclose(joined.fwd/(joined.sd21*np.sqrt(joined.H)),joined.y_vol,equal_nan=True)
    del f,y,joined
    assert not z.duplicated(['view','H','sid','asset']).any()
    np.testing.assert_allclose(z.cost_1x_bps,z.spread_bps/2+5,equal_nan=True)
    ic=pd.read_parquet(P/'ic.parquet')
    by=['view','H','sid']
    sub=ic[(ic.adv==level)&(ic.market==market)].set_index(by).sort_index()
    a=z[z.used&z.fwd.notna()]
    # independent rank correlation
    scores=['mix_resid','mom63']
    fields=scores+['fwd']
    group=[a[k] for k in by]
    ranks=a.groupby(by)[fields].rank()
    ranks-=ranks.groupby(group).transform('mean')
    k=ranks.pow(2).groupby(group).sum().pow(.5)
    corr=ranks[scores].mul(ranks.fwd,axis=0).groupby(group).sum().div(k[scores]).div(k.fwd,axis=0).fillna(0)
    np.testing.assert_allclose(sub[scores],corr,atol=1e-10)
    assert np.array_equal(a.groupby(by).size(),sub.observed)
    z=z[z.groupby(by).mix_resid.rank(method='first',ascending=False)<=10]
    v=read('costs')
    v=v[(v.market==market)&(v.adv==level)&v.subset.eq('top10')].set_index(['view','H']).sort_index()
    u=z.groupby(['view','H'],observed=True).cost_1x_bps
    np.testing.assert_allclose(v.cost_1x_bp,u.median(),equal_nan=True)
    np.testing.assert_allclose(v.coverage,u.count()/u.size())
