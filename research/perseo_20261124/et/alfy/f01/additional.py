from extend import fetch_slow,query,quote,fetch
import pandas as pd
from noise_f import green
def get():
    green()
    hist=pd.read_csv('../d01/private/USA_log.csv').set_index('session')
    q={}
    for dt in ['2025-02-21','2025-02-25','2025-03-10','2026-09-30','current']:
        ref='' if dt=='current' else " AS OF '"+hist.loc[dt,'commit_hash']+"'"
        q['solo_'+dt]=query(f"SELECT * FROM ohlcv{ref} WHERE date = '2025-02-21' AND act_symbol IN ('QQQH','NUSI','QQQ')")
    u={}
    for s,a,b in [('QQQH','2025-02-18','2025-02-26'),('SMH','2023-05-01','2023-05-10'),('DBXM.DE','2023-04-14','2023-04-28'),('LRUS.DE','2022-03-01','2022-03-11'),('CI3G.DE','2023-11-28','2023-12-05')]:
        start,end=[int(pd.Timestamp(d,tz='UTC').timestamp()) for d in (a,b)]
        u['hist_'+s]=f'https://query1.finance.yahoo.com/v8/finance/chart/{s}?period1={start}&period2={end}&interval=1d'
        if s in ['QQQH','SMH']:
            u['nasdaq_'+s]=f'https://api.nasdaq.com/api/quote/{s}/historical?assetclass=etf&fromdate={a}&todate={b}&limit=20'
            u['stock_'+s]=f'https://stockanalysis.com/etf/{s.lower()}/history/?p=custom&start={a}&end={b}'
    fetch(u,'screens2',4)
    fetch_slow(q,'single',3,45)
if __name__=='__main__':get()
