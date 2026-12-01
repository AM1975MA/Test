"""Cross-sectional choices. Instrument identifiers never determine a winning score."""
from pathlib import Path
import numpy as np
import pandas as pd
from quotes import PROJECT

# These instruments are factors in the inherited tracking/risk equations only.
MARKET_FACTOR = {'USA':'SPY','EU':'SXR8.DE','TR':'IE00B5BMR087'}


def scores(market):
    root = Path('review_src')
    if market == 'USA':
        paths = [next((root/'OLC99_Economic_Top10_20261112').rglob('USA_SCORES.csv.gz')),
                 next((root/'OLC100_FORWARD_TOP2_20261112').glob('USA_OLC19_CONTEXTUAL_FORWARD_SCORES.csv'))]
        field = 'TOP2_CONTEXT_REVALUE_FUSION'
        frames = [pd.read_csv(p, usecols=['signal_date','ticker',field]).rename(columns={field:'score'})
                  for p in paths]
    else:
        old = pd.read_csv(root/'PERSEO_U40/inputs/LOCAL_SCORES.csv.gz')
        path = 'u55/results/SCORES_LOCAL_EU.csv' if market=='EU' else 'u59/results/SCORES_LOCAL_TR.csv.gz'
        ext = pd.read_csv(PROJECT/path)
        old = old[old.market.eq(market)]
        frames = [old, ext[ext.signal_date.gt(old.signal_date.max())]]
    result = pd.concat(frames)
    result.signal_date = pd.to_datetime(result.signal_date)
    if result.duplicated(['signal_date','ticker']).any():
        raise ValueError('Duplicate published score')
    return result.pivot(index='signal_date',columns='ticker',values='score').sort_index()


def latest(frame, day):
    i = frame.index.searchsorted(day) - 1
    if i < 0 or (day-frame.index[i]).days > 7:
        raise ValueError(f'Missing prior monthly scores for {day}')
    return frame.index[i], frame.iloc[i]


def unique_best(values, highest=True):
    clean = values.dropna()
    if clean.empty:
        return None
    best = clean.max() if highest else clean.min()
    winners = clean.index[clean.eq(best)]
    return winners[0] if len(winners)==1 else None


def top_pair(values):
    first = unique_best(values)
    second = unique_best(values.drop(first)) if first is not None else None
    return first, second


def tracking(close, us_close, market, day, source_pair, permitted):
    common = close.index[close.index<day].intersection(us_close.index[us_close.index<day])
    lookback = common[-253:][::-5][::-1]
    result = pd.DataFrame(index=close.columns)
    winners = []
    for slot,source in enumerate(source_pair):
        chosen = None
        result[f'err{slot}'] = np.nan
        result[f'proxycorr{slot}'] = np.nan
        if source is not None and len(lookback)>=27:
            # U20 carries the last published close over exchange holidays. Never
            # create an observation before listing. Each pair needs 26 real weekly intervals.
            weekly = np.log(close.ffill().reindex(lookback)).diff().iloc[1:]
            usd = np.log(us_close.ffill().reindex(lookback)).diff().iloc[1:]
            hedged = weekly.sub(weekly[MARKET_FACTOR[market]]-usd[MARKET_FACTOR['USA']],axis=0)
            ref = usd[source]
            both=hedged.notna().mul(ref.notna(),axis=0)
            count=both.sum()
            candidate=hedged.where(both)
            ref_common=both.mul(ref,axis=0).where(both)
            dx=candidate-candidate.mean()
            dy=ref_common-ref_common.mean()
            ref_var=dy.pow(2).sum()
            err=np.sqrt((dx-dy).pow(2).sum()/ref_var.where(ref_var.gt(0)))
            corr=(dx*dy).sum()/np.sqrt(ref_var*dx.pow(2).sum()).replace(0,np.nan)
            valid=permitted & close.tail(63).notna().mean().ge(.90) & count.ge(26)
            result[f'weeks{slot}']=count
            if valid.any():
                result[f'err{slot}'] = err.where(valid)
                result[f'proxycorr{slot}'] = corr.where(valid)
                best = unique_best(err.where(valid),False)
                if best is not None and err[best]<=.75 and corr[best]>=.75:
                    chosen = best
        winners.append(chosen)
    return winners, result


def opportunity(history, table, legs):
    """Use actual common daily returns and exact last session of each completed month."""
    records = table[['score','eligible','trend']].copy()
    returns = history.tail(64).pct_change(fill_method=None).iloc[1:]
    names = list(dict.fromkeys(t for t in legs if t is not None))
    eligible = records.eligible & records.trend.gt(0) & records.score.notna()
    for i,t in enumerate(names):
        corr = returns.corrwith(returns[t])
        n = returns.notna().mul(returns[t].notna(),axis=0).sum()
        records[f'corr{i}'] = corr
        records[f'n{i}'] = n
        eligible &= n.ge(50) & corr.lt(.80)
    eligible &= ~records.index.isin(names)
    records['reserve_eligible'] = eligible & bool(names)
    pick = unique_best(records.score.where(records.reserve_eligible))
    return pick, records


def decide(day, market, close, us_close, local_scores, us_scores, allowed):
    hist = close.loc[close.index<day]
    usa = us_close.loc[us_close.index<day]
    stamp, score = latest(local_scores, day)
    us_stamp, us_score = latest(us_scores,day)
    table = pd.DataFrame({'score':score.reindex(hist.columns),'eligible':allowed & hist.iloc[-1].gt(0)})
    eligible_scores = table.score.where(table.eligible)
    table['rank'] = eligible_scores.rank(ascending=False,method='max')
    source_pair = top_pair(us_score.where(usa.iloc[-1].reindex(us_score.index).gt(0)))
    local = top_pair(eligible_scores)
    leaders = [None,None]
    if market != 'USA':
        leaders, candidates = tracking(hist,usa,market,day,source_pair,table.eligible)
        table = table.join(candidates)
    pair = list(leaders)
    reasons = ['proxy' if t is not None else 'local_score' for t in pair]
    for j in range(2):
        if pair[j] is None:
            proposed = local[j]
            if proposed is None or proposed == pair[1-j]:
                proposed = unique_best(eligible_scores.drop([pair[1-j]],errors='ignore'))
            pair[j] = proposed
    periods = hist.index.to_period('M')
    endings = hist.loc[~periods.duplicated(keep='last') & (periods < day.to_period('M'))].tail(10)
    table['trend'] = np.nan
    if len(endings)==10 and endings.index[-1].to_period('M')==day.to_period('M')-1:
        table['trend'] = (endings.iloc[-1]/endings.mean()-1).where(endings.notna().all())
    reserve, features = opportunity(hist,table,pair)
    table = table.join(features.drop(columns=['score','eligible','trend']))
    return dict(day=day,known=hist.index[-1],score_date=stamp,us_date=us_stamp,
                src=source_pair,pair=tuple(pair),reason=reasons,base_reserve=reserve,
                both_failed=market!='USA' and all(t is None for t in leaders),table=table)
