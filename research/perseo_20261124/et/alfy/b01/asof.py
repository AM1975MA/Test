"""Backward-only, descriptive evidence. A regulatory report never proves a daily quote."""
import numpy as np
import pandas as pd

def reg_us(dates,ids,reports,terminations):
    h=reports[reports.FUND_TICKER_SYMBOL.ne('')].copy()
    h['inverse']=h.IS_MULTI_INVERSE_INDEX.eq('Y')
    result=np.zeros((len(dates),len(ids)),bool)
    # First evidence for each ticker/series; second distinct series stops use from then on.
    ordered=(h.groupby(['FUND_TICKER_SYMBOL','SERIES_ID']).FILING_DATE.min().reset_index()
              .sort_values(['FILING_DATE','SERIES_ID']))
    if ordered.empty:return result
    ids=ids.rename('key')
    lead=ordered.drop_duplicates('FUND_TICKER_SYMBOL').set_index('FUND_TICKER_SYMBOL').reindex(ids)
    second=ordered[ordered.duplicated('FUND_TICKER_SYMBOL')].groupby('FUND_TICKER_SYMBOL').FILING_DATE.min()
    # Do not keep an old ticker after a change has been disclosed.
    switch=h.groupby(['SERIES_ID','FUND_TICKER_SYMBOL']).FILING_DATE.min().reset_index()
    switch=switch.merge(lead.dropna().reset_index().rename(columns={'index':'first_ticker','key':'first_ticker',
                  'FUND_TICKER_SYMBOL':'first_ticker'})[['SERIES_ID','first_ticker']],on='SERIES_ID')
    switch=switch.loc[switch.first_ticker!=switch.FUND_TICKER_SYMBOL].groupby('first_ticker').FILING_DATE.min()
    dead=terminations.groupby('SERIES_ID').FILING_DATE.min()
    lev=h[h.inverse].groupby('SERIES_ID').FILING_DATE.min()
    d=dates.to_numpy()[:,None]
    result=d>lead.FILING_DATE.to_numpy()[None,:]
    for end in [lead.SERIES_ID.map(dead),
                lead.SERIES_ID.map(lev),second.reindex(ids),switch.reindex(ids)]:
        e=end.to_numpy(dtype='datetime64[ns]')[None,:]
        result &= np.isnat(e)|(d<=e)
    return result
