from fetch_j import *
import re
import subprocess,csv
def run(venue):
 base=f'https://ftp.nyse.com/Historical%20Data%20Samples/TAQ%20NYSE%20{venue}%20BBO/'
 page=net.urlopen(base,timeout=45).read().decode()
 names=sorted(re.findall(r'href="(EQY_US_TAQ_[^"]*BBO[^"]*2026070.\.gz)".*? (\d+)\s*$',page,re.M))
 assert len(names)==12
 rows=[]
 def take(job):
  name,size,begin,last=job
  file=C/(name+'.'+str(begin))
  for t in range(5):
   try:
    if not file.exists() or file.stat().st_size!=last-begin+1:
     with net.urlopen(net.Request(base+name,headers={'Range':f'bytes={begin}-{last}'}),timeout=65) as r:
      assert r.status==206 and r.headers['Content-Range']==f'bytes {begin}-{last}/{size}',(r.status,r.headers['Content-Range'])
      data=r.read(last-begin+2);assert len(data)==last-begin+1
      file.write_bytes(data)
    return file
   except Exception as e:
    if t==4:raise
    time.sleep(2**t)
 for name,n in names:
  p=C/name;n=int(n);tmp=p.with_suffix('.part')
  if p.exists() and p.stat().st_size==n:continue
  start=tmp.stat().st_size if tmp.exists() else 0
  step=4<<20
  print('start',name,start,n,flush=True)
  jobs=[(name,n,j,min(n,j+step)-1) for j in range(start,n,step)]
  with cf.ThreadPoolExecutor(10) as pool,open(tmp,'ab') as out:
   for file in pool.map(take,jobs):
    out.write(file.read_bytes());out.flush();file.unlink()
  assert tmp.stat().st_size==n
  os.replace(tmp,p)
 for name,n in names:
  rows.append(fetch(base+name,name,int(n)))
  with open(C/(name+'.csv'),'w') as fout:
   subprocess.run([str(C/'snap'),str(C/name)],stdout=fout,check=True)
 with open('results/'+venue.lower()+'_sources.csv','w') as f:
  w=csv.writer(f);w.writerow(['file','url','size','sha256']);w.writerows(rows)
if __name__=='__main__':
 for v in ['TEXAS']:run(v)
