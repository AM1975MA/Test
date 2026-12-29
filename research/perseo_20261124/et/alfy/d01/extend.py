"""Record the SQL, raw response hash and explicitly reject incomplete pages."""
from online_d import *
import hashlib,concurrent.futures,urllib.request,json,csv
import pandas as pd
W=Path('private/web')
def fetch_slow(d,stem,workers=3,timeout=85):
    def go(t):
        k,url=t
        path=W/k
        try:
            if not path.exists():
                with urllib.request.urlopen(url,timeout=timeout) as f:data=f.read(7500000)
                if len(data)>=7500000:raise ValueError('oversize')
                path.write_bytes(data)
            data=path.read_bytes()
            r=json.loads(data)
            status='OK' if r.get('query_execution_status')=='Success' else r.get('query_execution_message','bad')[:90]
            return [k,url,status,len(r.get('rows',[])),hashlib.sha256(data).hexdigest()]
        except Exception as e:return [k,url,str(e)[:80],0,'']
    out=[]
    with concurrent.futures.ThreadPoolExecutor(workers) as pool:
        for fut in concurrent.futures.as_completed([pool.submit(go,t) for t in d.items()]):
            r=fut.result()
            out.append(r)
            print(stem,r[0],r[2],r[3],flush=True)
            with open('results/'+stem+'.csv','w') as f:
                w=csv.writer(f,lineterminator='\n');w.writerow(['key','url','status','rows','sha256']);w.writerows(sorted(out))
def quote(keys):return "('"+"','".join(keys)+"')"
def history():
    dates=pd.DataFrame(json.loads((W/'hist0').read_text())['rows'])
    dates['obs']=dates.message.str.extract(r'ohlcv (\d{4}-\d\d-\d\d) update')
    q={}
    for day in ['2023-12-05','2024-03-04','2025-03-18','2025-12-05','2026-09-22']:
        matches=dates[dates.obs==day]
        if len(matches)==1:
            sha=matches.iloc[0].commit_hash
            flt=" WHERE date='"+day+"' AND act_symbol IN ('SPY','ITB','GLD','AGG','QQQ','DIA','IWM','EFA','TLT','VTI')"
            q['asof_'+day]=query("SELECT * FROM ohlcv AS OF '"+sha+"'"+flt)
            q['today_'+day]=query("SELECT * FROM ohlcv"+flt)
    q['log_before']=query("SELECT commit_hash,date,message FROM dolt_log WHERE message LIKE 'ohlcv%' AND date<'2023-11-04' LIMIT 999")
    q['log_older']=query("SELECT commit_hash,date,message FROM dolt_log WHERE message LIKE 'ohlcv%' LIMIT 800 OFFSET 800")
    q['pairs_3']=pd.read_csv('results/pairs.csv').set_index('key').loc['pairs_3','url']
    q['check_split']=query("SELECT * FROM split WHERE ex_date BETWEEN '2026-01-24' AND '2026-11-02' ORDER BY act_symbol,ex_date LIMIT 1000")
    fetch_slow(q,'history',3)
def fills():
    symbols=sorted(pd.read_csv('../c01/private/USA_series.csv').key.dropna().unique())
    assert all("'" not in x for x in symbols)
    q={}
    for i in range(0,len(symbols),105):
        z=quote(symbols[i:i+105])
        q[f'pay_{i:04d}']=query(f"SELECT * FROM dividend WHERE act_symbol IN {z} AND ex_date BETWEEN '2026-01-24' AND '2026-11-02' ORDER BY act_symbol,ex_date LIMIT 1000")
    fetch_slow(q,'pay',3)
if __name__=='__main__':history() if 'history' in sys.argv else fills()
