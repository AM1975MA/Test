"""Regressions on the delivered observations. No network or original panels required."""
import numpy as np
import pandas as pd
import pytest
from replay import P,R,compare,CUT,MIN
from gate_e import M,CHECK,passed,read

def c(stem):return pd.read_csv(P/(stem+'.csv'))
def p(stem):return pd.read_parquet(P/(stem+'.parquet'))
def test_panels():
    a=read('coverage')
    assert set(a['panels'])==set(M)
    for m,z in a['panels'].items():
        assert z['start']=='2020-01-02' and z['end']=='2026-11-02'
        assert z['sensitive']<=z['research'] and z['research']>0
        assert z['unknown_or_conflict']>0 and z['exposed']==z['below_or_invalid']==z['approved']==z['risk_remains']==0

def test_prior():
    f=c('inputs')
    assert f[f.stage.eq('D')].prior_manifest.all() and f.prior_manifest.sum()==read('coverage')['prior_matched']
    assert (f.prior_manifest|f.earlier_inventory).all() and len(f)==15
    assert f.sha256.str.fullmatch('[a-f0-9]{64}').all()

def test_us_ids():
    f=c('USA_36')
    assert f.SERIES_ID.is_unique and f.key.is_unique and len(f)==36
    assert (f.outside&f.consistent).sum()==f.outside.sum()==9
    assert f.document.str.startswith('https://').all()
    assert not (f.known_at_decision|f.execution_authorized).any()

def test_us_month():
    f=c('USA_36')
    ok=f.consistent&f.both_months&~f.kind.str.startswith('planned')
    assert ok.equals(f.strict_01D) and ok.sum()==19
    assert f.consistent.sum()==31 and set(f[~f.consistent].key)=={'RUSL','IRET','BTEC','IUSS','ISEM'}

def test_trade_required():
    f=c('USA_36')
    for s in ('cx','db','fresh'):
        v=f[f['valid_'+s]]
        assert (v['volume_'+s]>0).all() and (v['close_'+s]>0).all()
        assert (v['close_'+s].between(v['low_'+s],v['high_'+s])).all()
    assert (f.valid_db|f.valid_cx|f.valid_fresh).equals(f.close_candidate.notna())
    assert not f.loc[f.key.isin(['WBIE','CHAD']),'valid_cx'].any()
    assert not (f.manual&f.consistent).any()

def test_disagreement():
    f=c('USA_36')
    assert not ((f.archive_disagreement|f.diff_bps.abs().ge(15))&f.consistent).any()
    assert f.query('evidence=="two_feeds"').diff_bps.abs().lt(15).all()
    assert f.rule_excluded.sum()==3

def test_terminal():
    f=c('USA_899_E')
    assert len(f)==899 and f.SERIES_ID.is_unique
    original=f.evidenced_last_price.notna()
    assert np.allclose(f.loc[original,'evidenced_last_price'],f.loc[original,'reconciled_E'])
    assert original.sum()==99 and f.reconciled_E.count()==118
    assert f.reconciled_E.notna().equals(f.reconciled_day_E.notna())
    assert not f.approved_for_model.any()

def test_xetra():
    f=c('XETRA_77')
    assert f['isin'].nunique()==len(f)==77 and f.name.notna().all()
    assert f.last_scheduled.notna().sum()==40
    assert f.conflict_day.sum()==3 and not f.loc[f.conflict_day,'last_scheduled'].notna().any()
    assert (f.difference_days[f.last_scheduled.notna()]>0).all() and not f.tr.any()
    assert f.loc[f.last_scheduled.notna(),'source_notice'].notna().all()

def test_indicative_prices():
    f=c('XETRA_77')
    assert f.eur.count()==65 and f.indicative_only.notna().sum()==13
    assert ((f.eur>0)&f.price_day.eq(f.last_scheduled)).equals(f.indicative_only.notna())
    assert not (f.xetra_exit_certified|f.approved_for_model).any()

def test_monthly_isolation():
    f=p('xetra_monthly_bounds')
    assert f.hindsight_only.all() and f.unknown.equals(f.book_upper_per_day_EUR.isna())
    assert (f[['low','could_reach','unknown']].sum(axis=1)==1).all()
    assert f.could_reach.sum()==201 and f.low.sum()==52537 and f.unknown.sum()==11271
    assert set(f[f.could_reach]['isin'])==set(read('eu')['reached'])

def test_2022():
    f=c('XETRA_77')
    assert f.max_2022_sample_adv21.notna().sum()==49
    assert f.loc[f.max_2022_sample_adv21.ge(MIN),'isin'].tolist()==['LU1923627092']

def test_versions():
    q=p('quarterly')
    assert not q.duplicated(['date','ticker']).any() and len(q)==540 and q.matched.sum()==451
    assert q.changed.sum()==203 and q.volume_changed.sum()==30
    assert q.date.eq(q.session).all() and not q.known_at_cutoff.any()
    assert q.loc[~q.matched,'close_then'].isna().all() and q.close_now.notna().all()
    assert q.loc[q['switch'],'session'].eq(CUT).all()

def test_lag_selection():
    a=c('selected')
    assert len(a)==390 and (pd.to_datetime(a.date)<pd.to_datetime(a.session)).all()
    assert (a.groupby('session').ticker.nunique()==26).all()

def test_full_windows():
    q=p('full_windows')
    assert (q.date<=q.session).all() and not q.known_at_cutoff.any()
    g=q.groupby(['ticker','session'])
    assert (g.date.nunique()==21).all() and len(g)==24
    assert (g.value_then.mean().ge(MIN)==g.value_now.mean().ge(MIN)).all()

def test_june():
    q=p('June_21')
    assert len(q)==546 and not q.approved_for_model.any() and q.revision.nunique()==1
    a=compare(q)
    b=c('June_listings').set_index('ticker').loc[a.index]
    assert np.allclose(a.archive,b.adv_then) and np.allclose(a.revised,b.adv_now)
    assert a.ok_archive.sum()==4 and a.ok_revised.sum()==8
    assert ((a.ok_archive!=b.liquid_research)==a.switch).all()
    assert set(a[a.switch].index)=={'CFO','FEM','RTH','UTEN'}
    assert b.nasdaq.sum()==9 and b.large.equals(b.nasdaq)
    assert (pd.to_datetime(b.usable_after)<=CUT).all()

def test_june_cause():
    a=compare(p('June_21'))
    assert a.switch.equals(a.by_volume) and not a.by_price.any()
    assert a.loc[a.switch,'days_volume_changed'].eq(21).all()

def test_future_mutation():
    q=p('June_21')
    f=q[q.date==CUT].copy()
    f['date']=CUT+pd.Timedelta(days=3)
    f['volume_then']=0
    f['close_now']=1e10
    pd.testing.assert_frame_equal(compare(q),compare(pd.concat([q,f])))

def test_reject_bad_observations():
    q=p('June_21')
    with pytest.raises(ValueError):compare(q.iloc[1:])
    with pytest.raises(ValueError):compare(pd.concat([q,q.iloc[:1]]))
    q.loc[q.index[0],'volume_then']=0
    with pytest.raises(ValueError):compare(q)

def test_scale():
    a=c('actions_E')
    assert len(a)==79 and a.audit_pass.sum()==60 and a.paired_nominal.sum()==59
    assert a.paired_nominal.equals(a.status.eq('paired'))
    assert a.status.value_counts().to_dict()==read('sensitivity')['scale']['status']
    b=a[a.paired_nominal]
    assert b.raw_first_day.all() and b.price_relative_error.abs().max()<=.002
    assert b.volume_relative_error.abs().max()<=.01 and b.max_turnover_error.max()<=.02

def test_nominal():
    q=p('nominal_observations')
    assert len(q)==354 and not q.approved_for_model.any()
    a=p('scale_checks')
    assert a.usable_scale.sum()==len(q)
    assert not a.loc[~a.usable_scale,['nominal_research_close','nominal_research_volume','return_by_units']].notna().any().any()
    assert (q.volume_raw>0).all() and (q.close_raw>0).all()

def test_mixed():
    a=c('actions_E').query('early_change')
    assert len(a)==11 and a.close_change_01D.abs().gt(.25).all() and a.close_change_market.abs().lt(.25).all()
    assert not a.prior_liquid.any() and not p('alias_exclusions').liquid_research.any()

def test_provider():
    q=p('provider_switches')
    b=pd.read_csv(R/'provider.csv')
    assert b.n.sum()==read('provider')['pairs']
    assert not q.duplicated(['ticker','date']).any() and len(q)==255
    assert (q['add']^q['remove']).all() and (q.external.ge(MIN)!=q.liquid_research).all()
    assert (q.volume_only.ge(MIN)!=q.liquid_research).sum()==252 and not q.approved_for_model.any()

def test_gate_fail_closed():
    assert not passed({}) and not passed(read('coverage')['inherited'])
    good={m:dict.fromkeys(CHECK,'PASS') for m in M}
    assert passed(good)
    for m in M:
        for k in CHECK:
            trial={x:d.copy() for x,d in good.items()}
            del trial[m][k]
            assert not passed(trial)
            trial[m][k]='UNVERIFIED'
            assert not passed(trial)
