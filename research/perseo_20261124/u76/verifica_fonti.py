"""Conservative admission of broker evidence for a purchase; times are UTC."""
import pandas as pd


def preopen_universe(names, facts, decision, opening):
    """Use only the last broker notice known by decision, effective at the opening.

    Columns: ticker, published_at, effective_from, effective_until, buyable.
    An empty or expired history supplies no permission to buy. A notice released
    after the decision cannot rewrite that decision. Inconsistent ties are rejected.
    """
    asof=pd.Timestamp(decision)
    execution=pd.Timestamp(opening)
    if pd.isna(asof) or pd.isna(execution) or asof.tzinfo is None or execution.tzinfo is None or asof>=execution:
        raise ValueError('Two timezone-aware timestamps are required in chronological order')
    result=pd.Series(False,index=pd.Index(names))
    if facts.empty:
        return result
    f=facts.copy()
    for c in ('published_at','effective_from','effective_until'):
        f[c]=pd.to_datetime(f[c],utc=True,errors='raise')
    f=f[f.published_at.le(asof) & f.effective_from.le(execution)]
    if not f.buyable.isin([True,False]).all():
        raise ValueError('A boolean buyability flag is required')
    if f.duplicated(['ticker','published_at']).any():
        raise ValueError('Conflicting broker notices for a ticker')
    latest=f.sort_values('published_at').drop_duplicates('ticker',keep='last').set_index('ticker')
    latest=latest[latest.effective_until.isna() | latest.effective_until.gt(execution)]
    ids=result.index.intersection(latest.index)
    result.loc[ids]=latest.loc[ids,'buyable'].astype(bool)
    return result


def confirmed_decision(day, market, close, us_close, local_scores, us_scores,
                       broker_facts, decision_time, opening_time, inputs_available_at):
    """Pre-order entry point for snapshots actually published by decision_time.

    Caller supplies immutable as-of price and score snapshots with provenance.
    This checks the recorded delivery time; authenticity comes from the source.
    """
    from selection import decide
    needed={'local_prices','us_prices','local_scores','us_scores'}
    if set(inputs_available_at)!=needed:
        raise ValueError('Missing source receipt')
    for when in inputs_available_at.values():
        stamp=pd.Timestamp(when)
        if pd.isna(stamp) or stamp.tzinfo is None or stamp>pd.Timestamp(decision_time):
            raise ValueError('Input was unavailable when the decision was made')
    session=pd.Timestamp(day)
    if session.tzinfo is not None or session!=session.normalize():
        raise ValueError('day must be the exchange session label')
    local_zone='America/New_York' if market=='USA' else 'Europe/Berlin'
    if pd.Timestamp(opening_time).tz_convert(local_zone).date()!=session.date():
        raise ValueError('Opening time and exchange session do not match')
    allowed=preopen_universe(close.columns,broker_facts,decision_time,opening_time)
    return decide(session,market,close,us_close,local_scores,us_scores,allowed)
