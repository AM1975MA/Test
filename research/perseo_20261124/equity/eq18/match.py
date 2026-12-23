from fonti import *
def leggi(k):
 z=json.load(open(F/k))['chart']['result'][0];m=z['meta']
 q=pd.DataFrame(z['indicators']['quote'][0],index=pd.to_datetime(z['timestamp'],unit='s',utc=True).tz_convert(m['exchangeTimezoneName']).strftime('%Y-%m-%d'));q.index.name='data'
 return q[['open','high','low','close','volume']].rename(columns=dict(zip(['open','high','low','close','volume'],list('ohlcv')))),m
