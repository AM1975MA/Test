"""Diagnosi lorda a rotazioni complete sui pesi e su un singolo sostituto ammissibile."""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent


def pairs(quotes, market):
    rotations = pd.read_csv(HERE / f'risultati/SEGNALI_{market}.csv', parse_dates=['date']).set_index('date')
    audit = pd.read_csv(HERE.parent / f'u87_selezione/results/CANDIDATI_{market}.csv.gz', parse_dates=['date'])
    eligible = audit[audit.reason.eq('OK')].sort_values(['date', 'rank', 'ticker'])
    challenger = eligible.drop_duplicates('date').set_index('date').ticker
    with np.load(quotes / f'{market}.npz') as raw:
        days = pd.DatetimeIndex(raw['dates'])
        opening, closing = (pd.DataFrame(raw[k], index=days, columns=raw['names']) for k in ('op', 'cl'))
    daily = np.log(opening / closing.shift()).clip(-0.1, 0.1) + np.log(closing / opening).clip(-0.1, 0.1)
    rows = []
    for start, end in zip(rotations.index, rotations.index[1:]):
        sig = rotations.loc[start]
        if pd.isna(sig.MOMENTO) or sig.days_with_new_weights == 0:
            continue
        prices = opening.loc[[start, end], [sig.a, sig.b]]
        if not np.isfinite(prices).all().all():
            continue
        ra, rb = (prices.iloc[-1]/prices.iloc[0]-1).values
        sign = 1 if sig.MOMENTO else -1
        past = daily.loc[daily.index < start, [sig.a, sig.b]].tail(63).dropna()
        relative = sign*(past.iloc[:, 0]-past.iloc[:, 1])
        assert len(past) == sig.observations and relative.sum() > 0
        confirmed = (relative > 0).sum() > len(relative)/2
        advantage = sign*(ra-rb)
        alt = challenger.get(start)
        switch = weekly = acted = np.nan
        if pd.notna(alt):
            assert alt not in (sig.a, sig.b)
            alt_prices = opening.loc[[start, end], alt]
            if np.isfinite(alt_prices).all():
                weight_b = 1/3 if sign > 0 else 2/3
                switch = (alt_prices.iloc[-1]/alt_prices.iloc[0]-1-rb)*weight_b
                calendar = days[(days >= start) & (days < end)]
                if len(calendar) >= 6:
                    tickers = [sig.b, alt]
                    initial = opening.loc[start, tickers]
                    known = closing.loc[calendar[4], tickers]
                    execution = opening.loc[calendar[5], tickers]
                    terminal = opening.loc[end, tickers]
                    if np.isfinite(np.r_[known, execution]).all():
                        b_ret, alt_ret = known / initial - 1
                        acted = bool(b_ret < 0 and alt_ret > b_ret)
                        b_after, alt_after = terminal / execution - 1
                        weekly = weight_b * execution[sig.b]/initial[sig.b] * (alt_after-b_after) if acted else 0.
        rows.append(dict(market=market, date=start, end=end, a=sig.a, b=sig.b, leader=sig.a if sign>0 else sig.b,
                         days=len(relative), favorable_days=(relative>0).sum(), confirmed=confirmed,
                         lead_return_spread=advantage, tilt_vs_equal=advantage/6,
                         majority_filter_vs_tilt=0 if confirmed else -advantage/6, challenger=alt,
                         swap_B_vs_tilt=switch, weekly_swap=acted, weekly_swap_vs_tilt=weekly))
    return rows


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('quotes', type=Path)
    args = parser.parse_args()
    records = [row for m in ['USA','EU','TR'] for row in pairs(args.quotes, m)]
    pd.DataFrame(records).to_csv(HERE / 'risultati/DIAGNOSI_COPPIA.csv', index=False, float_format='%.12g')
