from extend import *
import exchange_calendars as ec
from common import sql,series
def retry():
    t=pd.DataFrame(sql('check_split'))
    t=t[t.act_symbol.isin(series())&(t.act_symbol<'M')]
    cal=ec.get_calendar('XNYS').sessions_in_range('2026-01-01','2026-11-02')
    u={}
    for day,z in t.groupby('ex_date'):
        prev=cal[cal.get_loc(day)-1]
        u['isolated_'+day]=query(f"SELECT * FROM ohlcv WHERE date IN ('{prev.date()}','{day}') AND act_symbol IN {quote(sorted(z.act_symbol))}")
    fetch_slow(u,'isolated',3)
def exchange():
    q={}
    for row in pd.read_csv('exits.csv').query("market=='XETRA'").itertuples():
        start=(pd.Timestamp(row.day)-pd.Timedelta(days=6)).strftime('%Y-%m-%d')
        q['fwb_'+row.key]=f'https://api.boerse-frankfurt.de/v1/price_history?isin={row.key}&mic=XETR&minDate={start}&maxDate={row.day}&limit=20&offset=0'
        q['ark_'+row.key]='https://www.justetf.com/api/etfs/'+row.key+'/performance-chart?locale=en&currency=EUR&valuesType=MARKET_VALUE&dateFrom='+start+'&dateTo='+row.day
    fetch(q,'german',3)
if __name__=='__main__':exchange() if 'exchange' in sys.argv else retry()
