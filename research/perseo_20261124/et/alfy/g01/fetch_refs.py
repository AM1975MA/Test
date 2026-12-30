"""Recover public files matched against hashes previously recorded in B and C."""
from pathlib import Path
import csv,hashlib,time,concurrent.futures as cf,urllib.request,os
root=Path("cache")
root.mkdir(exist_ok=True)
def inventory():
    files={}
    for s in ['check','esma_month','esma_week','retry_firds']:
        for a in csv.DictReader(open('../b01/results/'+s+'.csv')):
            if a['name'].startswith('FULINS_C_') and a['status']=='200':
                files[a['name']]=(a['url'],a['sha256'])
    for a in csv.DictReader(open('../c01/private/WEB_sources.csv')):
        if a['key'].startswith(('book_','DLTINS_','dltidx')):files[a['key']]=(a['url'],a['sha256'])
    assert len(files)==500,len(files)
    return files
def get(r):
    k,(url,h)=r
    p=root/k
    for trial in range(3):
        try:
            if p.exists():b=p.read_bytes()
            else:
                with urllib.request.urlopen(url,timeout=45) as sock:b=sock.read()
            if hashlib.sha256(b).hexdigest()!=h:return k,'VERSION',len(b)
            if not p.exists():p.write_bytes(b)
            return k,'OK',len(b)
        except Exception as exc:
            err=str(exc)
            time.sleep(2**trial)
    return k,err,0
if __name__=='__main__':
    mapping=inventory()
    ordered=sorted(mapping.items(),key=lambda x: (not x[0].startswith(('book_','dltidx')),x[0].startswith('DLTI')))
    with cf.ThreadPoolExecutor(7) as ex,open('results/input_status.csv','w') as f:
        w=csv.writer(f)
        w.writerow(['key','status','bytes','expected_sha256'])
        for j,(k,s,n) in enumerate(ex.map(get,ordered)):
            w.writerow([k,s,n,mapping[k][1]])
            f.flush()
            if j%20==0 or s!='OK':print(j,k,s,n,flush=True)
