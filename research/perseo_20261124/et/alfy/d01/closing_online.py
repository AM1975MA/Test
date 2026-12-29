import sys
sys.path.append('../c01')
import ariva as ar
import pandas as pd
from concurrent.futures import ThreadPoolExecutor
q=pd.read_parquet('../b01/private/xeta.parquet')
d=q[q.termination.between('2020-01-02','2026-11-02')].groupby('isin').termination.min()
items=[(k,[str(t.to_period('M')-1),str(t.to_period('M'))]) for k,t in d.items()]
out=[];prices=[]
with ThreadPoolExecutor(max_workers=3) as pool:
    for p,b in pool.map(ar.lookup,items):
        out+=p
        prices+=b
        pd.DataFrame(out,columns=['key','month','url','sha256','bars','status']).to_csv('private/exit_log.csv',index=False)
        z=pd.DataFrame(prices,columns=['key','date','open','high','low','close','volume'])
        assert not z.duplicated(['key','date']).any()
        z.to_parquet('private/exit_hits.parquet',index=False)
