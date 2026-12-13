"""HF06B. Descriptive C01 replays for the four predeclared near-tie preferences."""
from concurrent.futures import ProcessPoolExecutor
from unittest.mock import patch
import os
import pandas as pd
import numpy as np
import conto06 as h

ARMS = ['Regolare', 'BassaVol', 'TotoStretto', 'Accordo']
BONUS, EPS = .0025, 1.e-12
KEY = h.K + ['arm']
NATIVE = ('nav','posizioni','eseguiti','mesi','metriche','riconciliazione')


def write(name, frame, zip=False):
    extension = '.csv.xz' if zip else '.csv'
    options = dict(compression={'method':'xz','preset':3}) if zip else {}
    frame.to_csv(h.OUT / ('B_conto_' + name + extension), index=False, **options)


def build():
    # Rebuild the adjacent, pre-choice universe, leaving all HF06 outputs untouched.
    with patch.object(h, 'write', lambda *args: None):
        frame, _ = h.build()
    frame = frame.drop(columns=h.ARMS)
    keys = h.H + ['row']
    cols = ['quality', 'vol21', 'large_width']
    data = pd.read_pickle('tmp/titoli.pkl')[keys+['Prezzo']].merge(
        pd.read_pickle('tmp/studio.pkl')[keys+cols], on=keys, validate='1:1')
    assert len(data)==1869 and data.row.is_unique
    z = data.set_index('row')[['Prezzo']+cols]
    active = frame.action.ne(0)
    assert active.sum()==202 and frame.fit.all()
    for col in z:
        a = frame.row_challenger.map(z[col])
        b = frame.row_old.map(z[col])
        frame[col] = (a-b).where(active, 0.)
    assert np.isfinite(frame[list(z)].values).all()
    np.testing.assert_allclose(frame.Prezzo*frame.weight,
        pd.read_csv(h.OUT/'conto_azioni.csv.xz').Prezzo, atol=1e-14)
    frame['near'] = active & frame.Prezzo.abs().le(BONUS)
    frame['Regolare'] = frame.near & frame.quality.gt(EPS)
    frame['BassaVol'] = frame.near & frame.vol21.lt(-EPS)
    frame['TotoStretto'] = frame.near & frame.large_width.lt(-EPS)
    frame['Accordo'] = frame.Regolare & frame.BassaVol
    frame['score'] = ((frame.Prezzo + BONUS)*frame.weight).where(frame.near,0.)
    write('azioni',frame.drop(columns=['challenger','old','keep']),True)
    options = []
    for arm in ARMS:
        s = frame.loc[~active | frame[arm]].copy()
        only = s.groupby(h.K).action.transform('size').eq(1)
        s.loc[only & s.reason.eq('ok'),'reason'] = 'no_preference'
        s[arm] = s.score
        options.extend((m,arm,s[s.market.eq(m)].reset_index(drop=True)) for m in h.M)
    return frame, options


def simulate(options):
    logs = [{k:pd.read_pickle(f'tmp/base_{m}_{k}.pkl') for k in NATIVE} for m in h.M]
    with ProcessPoolExecutor(int(os.environ.get('WORKERS','5'))) as pool:
        logs.extend(pool.map(h.worker,options))
    return {k:pd.concat([b[k] for b in logs if k in b and len(b[k])] or [logs[-1][k]],
                       ignore_index=True) for k in logs[-1]}


def audit(data, frame):
    rec = data['riconciliazione']
    pre = data['prefissi']
    omit = data['omissioni']
    metrics, monthly = data['metriche'], data['mesi']
    assert len(rec)==72 and len(metrics)==216 and len(monthly)==58*72
    assert len(pre)==84 and pre.err.max()<1.e-7 and (omit.empty or omit.error.max()<1.e-7)
    assert rec[['max_nav','max_quantity','max_cash','max_native']].max().max()<1.e-7
    assert rec.max_positions.max()<=2 and rec.min_cash.min()>-1.e-7 and rec.trail_changes.eq(0).all()
    main = metrics[metrics.period.eq('main')].set_index(h.KEY).sort_index()
    np.testing.assert_allclose(monthly.groupby(h.KEY).log.sum().sort_index(),main.log,atol=1.e-11,rtol=0.)
    signals = data['decisioni'][KEY+['scenario','proposal','action','reason','choices','proposal_cost',
        'proposal_net','net','scheduled','buy_on_day','orders_on_day','common_proposal','common_action']]
    info = frame[h.ID+['position','old_position','weight','veto','Prezzo','score','near']+ARMS]
    signals = signals.merge(info.rename(columns={'action':'proposal'}),on=h.K+['proposal'],validate='m:1')
    assert len(signals)==2784
    for arm in ARMS:
        t = signals[(signals.arm==arm)&signals.proposal.ne(0)]
        assert t[arm].all() and t.near.all() and t.proposal_net.gt(0.).all()
        assert t.action.eq(t.proposal.where(~t.veto,0)).all()
        np.testing.assert_allclose(t.proposal_net,(t.Prezzo+BONUS)*t.weight-t.proposal_cost,atol=1e-14)
    assert signals.loc[signals.proposal.eq(0),'action'].eq(0).all()
    write('segnali',signals,True)
    group = signals.assign(proposals=signals.proposal.ne(0),changes=signals.action.ne(0),
        vetoed=signals.reason.eq('veto'), buys=signals.action.ne(0)&signals.buy_on_day)
    counts = group.groupby(h.KEY)[['choices','proposals','changes','vetoed','buys']].sum()
    assert counts.changes.equals(main.loc[counts.index,'changes'].astype('int64'))
    rows=[]
    for (m,arm,sc), counts_row in counts.iterrows():
        a = main.loc[m,arm,sc]
        r = main.loc[m,'UNICA',sc]
        row = dict(market=m,arm=arm,scenario=sc,**counts_row.to_dict(),cagr=a.cagr,maxdd=a.maxdd)
        for col in ['cagr','maxdd','annual_turnover','fees','orders','stops','avg_exposure']:
            row['delta_'+col] = a[col]-r[col]
        rows.append(row)
    summary = pd.DataFrame(rows)
    write('confronti',summary)
    print(summary.query('scenario=="base"').to_string(index=False),flush=True)
    for k in ['metriche','mesi','riconciliazione','prefissi']:
        write(k,data[k],k=='mesi')
    write('omissioni',omit.assign(family=omit.groupby(['market','arm','family']).ngroup()),True)
    with patch.object(h, 'write', write):
        h.export(data)


if __name__=='__main__':
    parity = pd.read_csv(h.OUT/'parita.csv')
    assert len(parity)==36 and parity.max_nav.max()<1.e-7
    frame, options = build()
    audit(simulate(options),frame)
