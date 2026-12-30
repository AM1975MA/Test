from pathlib import Path
import csv,hashlib,time,concurrent.futures as cf,urllib.request
def get(r):
 p=Path('cache')/r['name']
 for i in range(3):
  try:
   if not p.exists():
    with urllib.request.urlopen(r['url'],timeout=35) as f:d=f.read()
   else:d=p.read_bytes()
   assert hashlib.sha256(d).hexdigest()==r['sha256']
   if not p.exists():p.write_bytes(d)
   return p.name,'OK'
  except Exception as e:
   err=str(e);time.sleep(2**i)
 return p.name,'error '+err
if __name__=='__main__':
 a=[r for r in csv.DictReader(open('../b01/results/ncen.csv')) if r['status']=='200']
 with cf.ThreadPoolExecutor(4) as pool:
  for k,s in pool.map(get,a): print(k,s,flush=True)
