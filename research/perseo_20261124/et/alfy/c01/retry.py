from online import *
from urllib.parse import quote
import sys
def first():
    s=pd.read_csv('private/gaps_us.csv')
    keys=sorted(set(s.key))
    codes="','".join(keys[115:230])
    u='https://www.dolthub.com/api/v1alpha1/post-no-preference/stocks/master?q='
    return {'gap_2026-09-21_115':u+quote("SELECT * FROM ohlcv WHERE date='2026-09-21' AND act_symbol IN ('"+codes+"')")}
def timed(it):
    k,u=it
    p=base/k
    try:
        if not p.exists():
            with urllib.request.urlopen(u,timeout=95) as r:b=r.read()
            j=json.loads(b)
            if j.get('query_execution_status')!='Success':raise ValueError('query')
            p.write_bytes(b)
        print(k,p.stat().st_size,flush=True)
        return [k,u,200,p.stat().st_size,hashlib.sha256(p.read_bytes()).hexdigest()]
    except Exception as e:
        print(k,str(e)[:45],flush=True)
        return [k,u,str(e)[:65],0,'']
if __name__=='__main__':
    import pandas as pd
    inputs=first()
    kind=sys.argv[1]
    if kind!='start':
        f=pd.read_csv('results/'+kind+'.csv')
        inputs={x.key:x.url for x in f.itertuples() if str(x.status)!='200'}
    with concurrent.futures.ThreadPoolExecutor(4) as pool:
        a=list(pool.map(timed,inputs.items()))
    pd.DataFrame(a,columns=['key','url','status','bytes','sha256']).to_csv('results/retry_'+kind+'.csv',index=False)
