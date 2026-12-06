"""Segnali disponibili prima dell'apertura e diagnostica a scadenza separata."""
import numpy as np
import pandas as pd

FLOOR = 1e-10
METHODS = ('U109', 'TREND', 'RISCHIO', 'RV21', 'COMBINATA')


def relative_trend(spread_returns):
    if not len(spread_returns) or not np.isfinite(spread_returns[-1]):
        return np.nan
    scores = []
    for horizon in (63, 126, 252):
        sample = spread_returns[-horizon:]
        valid = sample[np.isfinite(sample)]
        if len(sample) < horizon or len(valid) < .8 * horizon:
            return np.nan
        denominator = np.linalg.norm(valid - valid.mean())
        if denominator <= 0:
            return np.nan
        scores.append(np.tanh(valid.sum() / denominator))
    return np.mean(scores)


class PairHistory:
    def __init__(self, daily_pair, weight):
        series = pd.Series(daily_pair @ np.array([weight, 1-weight]))
        sq = series.pow(2)
        v5 = sq.rolling(5).mean()
        v21 = sq.rolling(21).mean()
        self.v21 = v21.to_numpy()
        self.v126 = sq.rolling(126).mean().to_numpy()
        self.v5 = v5.to_numpy()
        downside = series.clip(upper=0).pow(2).rolling(5).mean()
        self.x = np.column_stack([np.ones(len(series)), np.log(sq.clip(lower=FLOOR)),
                                  np.log(v5.clip(lower=FLOOR)), np.log(v21.clip(lower=FLOOR)),
                                  downside / v5.clip(lower=FLOOR)])

    def forecasts(self, t):
        """t è l'indice dell'ultima chiusura completata. Le etichette terminano al più in t."""
        past = np.arange(t-5, max(-1, t-5*157), -5, dtype=int)
        X = self.x[past]
        y = self.v5[past+5]
        valid = np.isfinite(X).all(axis=1) & np.isfinite(y)
        X = X[valid]
        y = np.log(np.maximum(FLOOR, y[valid]))
        pred = np.nan
        if len(y) >= 52 and np.isfinite(self.x[t]).all():
            beta, _, rank, _ = np.linalg.lstsq(X, y, rcond=None)
            if rank == X.shape[1]:
                with np.errstate(over='ignore', under='ignore'):
                    pred = np.exp(self.x[t] @ beta) * np.exp(y-X @ beta).mean()
                if not np.isfinite(pred) or pred <= 0:
                    pred = np.nan
        return self.v126[t], self.v21[t], pred, len(y)


def scale(reference, prediction):
    if np.isfinite(reference) and np.isfinite(prediction) and prediction > 0:
        return min(1., np.sqrt(reference / prediction))
    return 1.


def construct(m, base):
    q = m.q
    idx = m.close.index
    names = pd.Index(q['tickers'])
    assert m.close.columns.equals(names[:-2])
    arithmetic = m.close.pct_change(fill_method=None).to_numpy()
    log_returns = np.log(m.close).diff().to_numpy()
    first_week = ~m.days.to_period('W-FRI').duplicated()
    outputs = {key: base.copy() for key in METHODS}
    signals = []
    history = {}
    weight = .5
    trend_weight = .5
    risk = rv = 1.
    for k, day in enumerate(m.days):
        a, b = q['d1'][0,k], q['d2'][0,k]
        if max(a,b) >= len(names)-2 or a == b:
            continue
        if q['events'][k] or first_week[k]:
            t = idx.get_loc(day)-1
            if t < 0:
                continue
            score = np.nan
            if q['events'][k]:
                native = m.plans.at[day, 'quota_a_se_coppia']
                weight = native if np.isfinite(native) else .5
                spread = log_returns[max(0,t-251):t+1,a] - log_returns[max(0,t-251):t+1,b]
                score = relative_trend(spread)
                trend_weight = weight
                if np.isfinite(score) and score != 0:
                    trend_weight = 2/3 if score > 0 else 1/3
            key = a,b,weight
            if key not in history:
                history[key] = PairHistory(arithmetic[:,[a,b]], weight)
            ref, v21, har, n = history[key].forecasts(t)
            risk, rv = scale(ref,har), scale(ref,v21)
            signals.append(dict(date=day,known=idx[t],a=names[a],b=names[b],
                                plan=bool(q['events'][k]), weekly=bool(first_week[k]),
                                weight=weight,trend_weight=trend_weight,score=score,
                                var126=ref,rv21=v21,har=har,n_train=n,f_har=risk,f_rv=rv))
        for method in METHODS[1:]:
            row = outputs[method][k]
            mass = row[a]+row[b]
            if method in ('TREND','COMBINATA') and min(row[a], row[b])>1e-10:
                row[a], row[b] = mass*trend_weight, mass*(1-trend_weight)
            f = risk if method in ('RISCHIO','COMBINATA') else rv if method=='RV21' else 1.
            row[[a,b]] *= f
            row[-2] += mass*(1-f)
    for targets in outputs.values():
        np.testing.assert_allclose(targets.sum(axis=1), 1., atol=1e-10)
        assert targets.min()>-1e-10
    signals = pd.DataFrame(signals).set_index('date')
    assert (signals.known<signals.index).all()
    return outputs, signals


def outcomes(m, signals):
    """Diagnosi successiva all'emissione. Non restituisce alcun input per gli ordini."""
    q = m.q
    names = pd.Index(q['tickers'])
    r = m.close.pct_change(fill_method=None)
    records = []
    # Boundaries include cash-only plans, and the final marked opening.
    boundaries = m.plans.index.union(m.days[[-1]])
    next_week = -1
    for date, s in signals.iterrows():
        a,b = names.get_indexer([s.a,s.b])
        i = m.days.get_loc(date)
        t = r.index.get_loc(date)
        result = dict(date=date)
        if s.plan:
            j = boundaries.searchsorted(date,side='right')
            if j<len(boundaries):
                e = m.days.get_loc(boundaries[j])
                if q['observed'][[i,e]][:,[a,b]].all():
                    ra,rb = q['O'][e,[a,b]] / q['O'][i,[a,b]] - 1
                    result.update(plan_end=m.days[e],ra=ra,rb=rb)
        if s.weekly and t >= next_week and t+5 <= len(r) and np.isfinite([s.har,s.rv21]).all() and s.rv21>0:
            y = r.iloc[t:t+5,[a,b]].to_numpy() @ np.array([s.weight,1-s.weight])
            if np.isfinite(y).all():
                result.update(week_end=r.index[t+4],rv_next5=np.mean(y*y))
                next_week=t+5
        records.append(result)
    return signals.join(pd.DataFrame(records).set_index('date'))
