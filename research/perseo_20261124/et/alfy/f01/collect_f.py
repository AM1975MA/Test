from extend import fetch_slow,query,quote,fetch
import pandas as pd
from pathlib import Path
from noise_f import green
def get():
    green()
    hist=pd.read_csv('../d01/private/USA_log.csv').set_index('session')
    q={}
    for sym,start,end,ds in [('QQQH','2025-02-18','2025-02-26',['2025-02-21','2025-02-24','2025-03-05']),
                             ('SMH','2023-05-01','2023-05-09',['2023-05-02','2023-05-05','2023-05-09'])]:
        names=('QQQH','NUSI') if sym=='QQQH' else ('SMH',)
        for dt in ds+['current']:
            if dt!='current' and dt not in hist.index:continue
            ref='' if dt=='current' else " AS OF '"+hist.loc[dt,'commit_hash']+"'"
            q[sym+dt]=query(f"SELECT * FROM ohlcv{ref} WHERE date BETWEEN '{start}' AND '{end}' AND act_symbol IN {quote(names)}")
    fetch_slow(q,'snapshots',3,55)
    u={s+str(i):f'https://chartexchange.com/symbol/nasdaq-{s}/historical/?page={i}' for s,j in [('smh',[3,4,5]),('qqqh',[1,2,3])] for i in j}
    u['qqdata']='https://datacedar.com/markets/nasdaq/qqqh'
    fetch(u,'screens',3)
if __name__=='__main__':get()
