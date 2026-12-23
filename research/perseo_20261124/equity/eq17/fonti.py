from inventario import *
import requests,concurrent.futures as cf,re,time,datetime as dt,json,hashlib,threading
from bs4 import BeautifulSoup
F=T/'ft';F.mkdir(exist_ok=True)
events=['G2X','W1TB','VVSM','CIB0'];main=['SXR8','EXSA']+events
tl=threading.local()
def get(u):
 if not hasattr(tl,"session"):tl.session=requests.Session()
 r=tl.session.get(u,timeout=28);r.raise_for_status();return r
def one(s):
 try:
  loc=F/(s+'.txt')
  if not loc.exists():
   u=f'https://markets.ft.com/data/etfs/tearsheet/historical?s={s}:GER:EUR'
   r=get(u);c=__import__('html').unescape(r.text)
   if not f'{s}:GER:EUR' in c or not re.search('"xid":"(\\d+)"',c):return s,'nessuna scheda'
   xid=re.search('"xid":"(\\d+)"',c)[1];title=re.search('<title>(.*?)</title>',c,re.S)[1]
   if s+':GER:EUR' not in title:return s,'titolo'
   loc.write_text(xid+'\n'+title)
  xid=loc.read_text().splitlines()[0]
  for a,b in [('2019-02-01','2026-11-02')]:
   fn=F/(s+'_full.csv.gz')
   if fn.exists():continue
   u=f'https://markets.ft.com/data/equities/ajax/get-historical-prices?startDate={a.replace("-","/")}&endDate={b.replace("-","/")}&symbol={xid}'
   t=get(u).json()['html']
   rows=[]
   for tr in re.findall(r'<tr.*?>(.*?)</tr>',t,re.S):
    ds=re.findall('<td[^>]*>(.*?)</td>',tr)
    if len(ds)!=6:continue
    first=lambda x:re.sub('<[^>]+>','',x.split('</span>')[0])
    rows.append([dt.datetime.strptime(first(ds[0]),'%A, %B %d, %Y').date(),*[float(first(x).replace(',','')) if first(x)!='-' else 0 for x in ds[1:]]])
   if rows:pd.DataFrame(rows,columns='date o h l c v'.split()).to_csv(fn,index=False)
  return s,'ok'
 except Exception as e:return s,str(e)[:90]
g=pd.read_csv(T/'casi.csv'); dates={'2023-12-04':'2023-11-28','2023-12-05':'2023-11-28','2023-12-06':'2023-11-28','2025-10-24':'2025-10-20','2026-03-06':'2026-03-02'}
g=g[g.giorno.isin(dates)&g.symbol.str.endswith('.DE')];needs=set(zip(g.symbol.str[:-3],g.giorno.map(dates)))
sel=pd.read_csv('tmp16/scelti.csv').ticker.str[:-3].tolist()
syms=list(dict.fromkeys(main+sel+pd.read_csv(T/'universo.csv').query("area!='USA'").symbol.loc[lambda x:x.str.endswith('.DE')].str[:-3].tolist()))
if __name__=='__main__':
 with cf.ThreadPoolExecutor(8) as ex:
  for i,q in enumerate(ex.map(one,syms)):print(i,*q,flush=True)
