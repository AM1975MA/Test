"""Download public sample sessions. Check the full gzip stream when parsing."""
import urllib.request as net,hashlib,concurrent.futures as cf,os,time
from pathlib import Path
C=Path('cache')
def fetch(url,name,n=None):
 p=C/name
 for i in range(3):
  try:
   if not p.exists() or (n and p.stat().st_size!=n):
    with net.urlopen(url,timeout=140) as r, open(p.with_suffix('.part'),'wb') as f:
     assert r.status==200
     while buf:=r.read(1<<20): f.write(buf)
    if n:assert f.tell()==n if not f.closed else p.with_suffix('.part').stat().st_size==n
    os.replace(p.with_suffix('.part'),p)
   with open(p,'rb') as f:s=hashlib.file_digest(f,'sha256').hexdigest()
   print(name,p.stat().st_size,s,flush=True)
   return name,url,p.stat().st_size,s
  except Exception as e:print(name,str(e)[:120],flush=True);time.sleep(i+1)
 raise IOError(name)
def usa():
 base='https://ftp.nyse.com/Historical%20Data%20Samples/'
 files=[('TAQ%20NYSE%20ARCA%20BBO/',f'EQY_US_TAQ_ARCA_BBO_{channel}_2026070{day}.gz',n) for channel,day,n in [(1,1,359371630),(2,1,341365823),(1,2,481841353),(2,2,434210882)]]
 files+=[('DAILY%20TAQ/',f'EQY_US_ALL_REF_MASTER_2026070{day}.gz',n) for day,n in [(1,435781),(2,436154)]]
 with cf.ThreadPoolExecutor(4) as pool:
  rows=list(pool.map(lambda x:fetch(base+x[0]+x[1],x[1],x[2]),files))
 import csv
 with open('results/us_sources.csv','w') as f:
  w=csv.writer(f);w.writerow(['file','url','size','sha256']);w.writerows(rows)
if __name__=='__main__':usa()
