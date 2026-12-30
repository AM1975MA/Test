from fetch_j import *
import csv
def run():
 files=[]
 for category,name,sz in [('VOLUME%20SUMMARY','ALL_SUM_DOLVOL',(3074049,3064042)),('TAQ%20CLOSING%20PRICES','ARCA_SUM_CLOSE',(1053995,1054523))]:
  for day in [1,2]:
   f=f'EQY_US_{name}_2026070{day}.txt'
   url=f'https://ftp.nyse.com/Historical%20Data%20Samples/{category}/{f}'
   files.append((url,f,sz[day-1]))
 def get(row):
  url,name,n=row
  file=C/name
  for i in range(5):
   if file.exists() and file.stat().st_size==n:break
   try:
    with net.urlopen(net.Request(url,headers={'Range':f'bytes=0-{n-1}'}),timeout=45) as r:
     b=r.read()
     assert len(b)==n and b.startswith(b'A|')
     file.write_bytes(b)
   except Exception as e:print(e,flush=True);time.sleep(i+1)
  assert file.stat().st_size==n
  return fetch(url,name,n)
 with cf.ThreadPoolExecutor(2) as pool:
  rows=list(pool.map(get,files))
 with open('results/daily_sources.csv','w') as stream:
  w=csv.writer(stream);w.writerow(['file','url','size','sha256']);w.writerows(rows)
if __name__=='__main__':run()
