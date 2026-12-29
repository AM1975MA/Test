from extend import query,quote,fetch_slow
from noise_f import green
import pandas as pd
if __name__=='__main__':
    green()
    hist=pd.read_csv('../d01/private/USA_log.csv').set_index('session')
    print(hist.index[-4:])
    q={}
    for dt in ['2026-10-12','2026-10-15','2026-11-02','current']:
        if dt!='current' and dt not in hist.index:continue
        ref='' if dt=='current' else " AS OF '"+hist.loc[dt,'commit_hash']+"'"
        q['scale_'+dt]=query(f"SELECT * FROM ohlcv{ref} WHERE date IN ('2026-10-08','2026-10-09','2026-10-12','2026-10-13') AND act_symbol IN ('CARY','AOHY','MBS')")
    fetch_slow(q,'scale_audit',3,55)
