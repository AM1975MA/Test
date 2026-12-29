from online_d import *
import pandas as pd
import exchange_calendars as ec
def fetch_history():
    prefix='https://huggingface.co/datasets/paperswithbacktest/Stocks-Daily-Splits/resolve/main/'
    panel='https://www.ishares.com/us/products/etf-investments'
    u=dict(datasets=prefix+'data/train-00000-of-00001.parquet',active=panel,
       ishlist='https://www.ishares.com/us/products/etf-investments/1464253357814.ajax?fileType=xls&fileName=iShares-ETF-Screener&dataType=fund',
       ishls='https://www.ishares.com/us/products/etf-investments/1464253357814.ajax?fileType=csv&fileName=iShares-ETF-Screener&dataType=fund',
       ishi='https://www.ishares.com/us/products/etf-investments/1464253357814.ajax?fileType=json&fileName=iShares-ETF-Screener&dataType=fund',
       rawsplit='https://huggingface.co/api/datasets/Quotelinks/stock-splits',
       rawrev='https://huggingface.co/api/datasets/Quotelinks/reverse-stock-splits',
       nasetf='https://www.nasdaqtrader.com/Trader.aspx?id=TradeHaltHistory',
       etfc='https://www.etf.com/sections/etf-closures/2024-etf-closures',
       closes='https://www.etf.com/etf-watch-tables/etf-closures',
       sspl='https://www.ssga.com/us/en/intermediary/resources/documents',
       dbs='https://www.cashmarket.deutsche-boerse.com/cash-en/Newsroom/xetra-newsboard',
       xeth='https://api.boerse-frankfurt.de/v1/price_history?isin=IE00B5BMR087&mic=XETR&minDate=2023-12-01&maxDate=2023-12-08&limit=100&offset=0')
    for num in range(3):
        sql=f'SELECT commit_hash,date,message,commit_order FROM dolt_log LIMIT 900 OFFSET {num*900}'
        u['log'+str(num)]=query(sql)
    for num in [0,1,2]:
        sql=f"SELECT commit_hash,date,message FROM dolt_log WHERE message LIKE 'ohlcv%' LIMIT 800 OFFSET {num*800}"
        u['hist'+str(num)]=query(sql)
    u['dvchk']=query("SELECT * FROM dolt_diff_ohlcv WHERE to_act_symbol='SPY' AND to_date='2024-03-04' LIMIT 20")
    u['dnight']=query("SELECT * FROM ohlcv AS OF TIMESTAMP('2024-03-05 13:30:00') WHERE date='2024-03-04' AND act_symbol='SPY'")
    for t in ['ohlcv','dividend','split']:
        u['schema_'+t]=query("SHOW CREATE TABLE "+t)
    fetch(u,'reference',5)
def fetch_split():
    issues=pd.read_csv('private/inspect.csv',parse_dates=['date'])
    fresh=issues[issues.date>='2026-01-28']
    cal=ec.get_calendar('XNYS').sessions_in_range('2026-01-01','2026-11-02')
    u={}
    # Retrieve just the two required dates. Keep queries below the response cap.
    for ix,part in enumerate([fresh[fresh.date.dt.month.between(a,b)] for a,b in [(2,3),(4,5),(6,7),(8,9)]]):
        i=cal.get_indexer(part.date)
        assert (i>=1).all()
        dates=sorted(set(cal[i].union(cal[i-1]).strftime('%Y-%m-%d')))
        keys=sorted(set(part.key))
        assert len(dates)*len(keys)<980
        dt="','".join(dates)
        k="','".join(keys)
        u['pairs_'+str(ix)]=query(f"SELECT * FROM ohlcv WHERE date IN ('{dt}') AND act_symbol IN ('{k}')")
    fetch(u,'pairs',3)
if __name__=='__main__':
    fetch_split() if 'pairs' in sys.argv else fetch_history()
