"""ISIN based search. Accept only historical EUR pages explicitly selecting Xetra."""
from online import *
import re,html,gzip,sys
import pandas as pd
import numpy as np
from threading import Event,Lock
from urllib.parse import urlparse
stop=Event()
lock=Lock()
last=0.
dest=Path('private/ariva')
dest.mkdir(exist_ok=True,parents=True)
def load(k,url):
    global last
    path=dest/(k+'.gz')
    if not path.exists():
        if stop.is_set():raise ValueError('stopped')
        with lock:
            time.sleep(max(0,last+.95-time.monotonic()))
            last=time.monotonic()
        try:
            with urllib.request.urlopen(url,timeout=22) as f:
                data=f.read(1300000)
            path.write_bytes(gzip.compress(data,mtime=0))
        except urllib.error.HTTPError as ex:
            if ex.code in (403,429):stop.set()
            raise
    data=gzip.decompress(path.read_bytes())
    return data.decode('utf-8','replace'),hashlib.sha256(data).hexdigest()

def extract(s,isin,month):
    title=re.search('<title>(.*?)</title>',s,re.S)
    if not title or isin not in title[1]:raise ValueError('isin')
    if not re.search(r'<option [^>]*selected[^>]*>Xetra</option>',s):raise ValueError('venue')
    data=[]
    for row in re.findall('<tr[^>]*>(.*?)</tr>',s,re.S):
        cells=[html.unescape(re.sub('<.*?>','',p)).strip() for p in re.findall('<td[^>]*>(.*?)</td>',row,re.S)]
        if len(cells)!=8 or not re.fullmatch(r'\d\d\.\d\d\.\d\d',cells[0]):continue
        if not all('€' in a for a in cells[1:5]):continue
        dt=pd.to_datetime(cells[0],format='%d.%m.%y')
        if dt.strftime('%Y-%m')!=month:continue
        try:v=[float(x.replace('€','').replace('.','').replace(',','.').strip()) for x in cells[1:5]+[cells[6]]]
        except ValueError:continue
        o,h,l,c,t=v
        if l>0 and l<=min(o,c) and h>=max(o,c) and t>0 and t==int(t):data.append((isin,dt,*v))
    if not data:raise ValueError('no matched EUR records')
    return data

def lookup(item):
    isin,periods=item
    paths=[]
    records=[]
    url='https://www.ariva.de/search/search.m?searchname='+isin
    try:
        s,sha=load(isin,url)
        paths.append([isin,'profile',url,sha,0,'OK'])
        l=re.search('<link[^>]*canonical[^>]*href="(https://www.ariva.de/etf/[^"?]+)"',s)
        if not l:l=re.search('"(https://www.ariva.de/etf/[^"/]+)"',s)
        if not l or isin not in re.search('<title>(.*?)</title>',s,re.S)[1]:raise ValueError('no_profile')
        for month in periods:
            d=pd.Period(month).end_time.strftime('%Y-%m-%d')
            url=l[1].rstrip('/')+'/kurse/historische-kurse?boerse_id=45&month='+d
            sha=''
            try:
                s,sha=load(isin+'_'+month,url)
                bars=extract(s,isin,month)
                paths.append([isin,month,url,sha,len(bars),'OK'])
                records.extend(bars)
            except Exception as e:paths.append([isin,month,url,sha,0,str(e)[:72]])
    except Exception as e:paths.append([isin,'lookup',url,'',0,str(e)[:72]])
    print(isin,len(records),paths[-1][-1],flush=True)
    return paths,records
def main(limit):
    alerts=pd.read_parquet('../b01/private/TR_948.parquet')
    alerts['month']=alerts.signal.dt.strftime('%Y-%m')
    prefs=alerts.groupby('isin').original_adv.max().sort_values(ascending=False)
    # This sets the order for manual-source investigation only.
    groups=alerts.groupby('isin').month.unique()
    items=[(k,sorted(set(groups[k]))) for k in prefs.index[:limit]]
    out=[];prices=[]
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        for i,(p,b) in enumerate(pool.map(lookup,items)):
            out+=p
            prices+=b
            if (i+1)%10==0 or i+1==len(items):
                pd.DataFrame(out,columns=['key','month','url','sha256','bars','status']).to_csv('private/ariva_log.csv',index=False)
                q=pd.DataFrame(prices,columns=['key','date','open','high','low','close','volume'])
                assert not q.duplicated(['key','date']).any()
                q.to_parquet('private/ariva.parquet',index=False)
if __name__=='__main__':main(int(sys.argv[1]))
