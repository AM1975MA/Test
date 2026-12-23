from inventario import *
import requests,concurrent.futures as cf,threading,datetime as dt
Y=T/'yahoo';Y.mkdir(exist_ok=True)
local=threading.local()
def get(s):
 if not hasattr(local,'session'):
  local.session=requests.Session()
  local.session.headers['User-Agent']='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36'
 try:
  f=Y/(s+'.csv.gz')
  if f.exists():return s,'in archivio'
  r=local.session.get(f'https://query1.finance.yahoo.com/v8/finance/chart/{s}',params={'period1':1072915200,'period2':1794528000,'interval':'1d','events':'div,splits'},timeout=25)
  r.raise_for_status()
  z=r.json()['chart']['result'][0];meta=z['meta'];assert meta['symbol']==s
  b=pd.DataFrame(z['indicators']['quote'][0],index=pd.to_datetime(z['timestamp'],unit='s',utc=True).tz_convert(meta['exchangeTimezoneName']).normalize().tz_localize(None))
  b['adj']=z['indicators']['adjclose'][0]['adjclose'];b.index.name='date';b.to_csv(f)
  return s,meta['currency'],meta['fullExchangeName'],len(b)
 except Exception as e:return s,str(e)[:95]
g=pd.read_csv(T/'universo.csv');syms=list(dict.fromkeys('G2X.DE W1TB.DE VVSM.DE CIB0.DE SXR8.DE EXSA.DE OD7F.DE OD7L.DE 36B6.DE IS0D.DE IQQB.DE SMLD.DE XMBR.DE LBRA.DE'.split()+g[~g.symbol.str.endswith('.DE')].symbol.tolist()))
if __name__=='__main__':
 with cf.ThreadPoolExecutor(3) as ex:
  for a in ex.map(get,syms):print(*a,flush=True)
