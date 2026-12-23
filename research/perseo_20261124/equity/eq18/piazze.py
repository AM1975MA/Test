from fonti import *
import re,datetime as dt,html
def scarica(s):
 try:
  f=F/(s+'.csv.gz');loc=F/(s+'.txt')
  if f.exists():return
  url='https://markets.ft.com/data/etfs/tearsheet/historical?s='+s.replace('_',':')
  r=requests.get(url,timeout=20);r.raise_for_status();c=html.unescape(r.text)
  title=re.search('<title>(.*?)</title>',c,re.S)[1]
  print(s,title[:110],flush=True)
  if s.replace('_',':') not in title:return
  xid=re.search(r'"xid":"(\d+)"',c)[1];loc.write_text(url+'\n'+xid+'\n'+title)
  u='https://markets.ft.com/data/equities/ajax/get-historical-prices?startDate=2019/02/01&endDate=2026/11/02&symbol='+xid
  r=requests.get(u,timeout=24);r.raise_for_status();t=r.json()['html']
  rows=[]
  for tr in re.findall(r'<tr.*?>(.*?)</tr>',t,re.S):
   ds=re.findall('<td[^>]*>(.*?)</td>',tr)
   if len(ds)!=6:continue
   first=lambda x:re.sub('<[^>]+>','',x.split('</span>')[0])
   rows.append([dt.datetime.strptime(first(ds[0]),'%A, %B %d, %Y').date(),*[float(first(x).replace(',','')) if first(x)!='-' else 0 for x in ds[1:]]])
  if rows:pd.DataFrame(rows,columns='date o h l c v'.split()).to_csv(f,index=False)
 except Exception as e: print(s,str(e)[:65])
if __name__=='__main__':
 tick='EMUD_LSE_GBP EMUD_LSE_GBX XFNT_LSE_USD XNNV_LSE_USD XNGI_LSE_USD XGEN_LSE_USD MDX_PAR_EUR MD4X_FRA_EUR MD4X_MIL_EUR'.split()
 with cf.ThreadPoolExecutor(4) as ex:list(ex.map(scarica,tick))
