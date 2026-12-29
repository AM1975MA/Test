from extend import *
import numpy as np
def more():
    old=pd.read_csv('../c01/results/recent.csv').set_index('key')
    q={k:old.loc[k,'url'] for k in ('splits_A','splits_G')}
    q['start_us']=query("SELECT commit_hash,date,message FROM dolt_log WHERE message LIKE 'ohlcv%' LIMIT 175 OFFSET 800")
    q['start_us2']=query("SELECT commit_hash,date,message FROM dolt_log WHERE message LIKE 'ohlcv%' LIMIT 200 OFFSET 975")
    q['start_db']=query("SELECT commit_hash,date,message FROM dolt_log WHERE commit_order <= 15 LIMIT 20")
    q['log_2019']=query("SELECT commit_hash,date,message FROM dolt_log WHERE YEAR(date)<2023 LIMIT 30")
    # Verify a narrow set of previous price gaps where the archive lacked raw pairs.
    d=pd.read_csv('private/inspect.csv',parse_dates=['date'])
    import exchange_calendars as ec
    cal=ec.get_calendar('XNYS').sessions_in_range('2019-01-01','2026-11-02')
    for year in range(2020,2026):
        part=d[d.date.dt.year==year]
        keys=set(part.key)
        i=cal.get_indexer(part.date)
        assert (i>0).all()
        dates=set(cal[i].union(cal[i-1]).strftime('%Y-%m-%d'))
        if year==2022:dates.update(['2022-03-25','2022-03-28','2022-06-10','2022-06-13'])
        if year==2023:dates.update(['2023-08-14','2023-08-15'])
        if year==2020:dates.update(['2020-12-04','2020-12-07'])
        if year==2025:keys.add('QQQH')
        if year==2022:keys.add('LOWC')
        assert len(dates)*len(keys)<980
        q['oldpairs_'+str(year)]=query(f"SELECT * FROM ohlcv WHERE date IN {quote(sorted(dates))} AND act_symbol IN {quote(sorted(keys))}")
    fetch_slow(q,'extra',3)
if __name__=='__main__':more()
