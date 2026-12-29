from common import *
from extend import fetch_slow,quote,query
if __name__=='__main__':
    a=announcements()
    print(a.shape,a.day.min(),a.day.max(),flush=True)
    t=a[a.day.gt('2026-01-28')]
    targets={}
    for day,g in t.groupby('day'):
        targets['exit_'+str(day.date())]=query(f"SELECT * FROM ohlcv WHERE date='{day.date()}' AND act_symbol IN {quote(sorted(g.key))}")
    new=pd.DataFrame(sql('check_split')).rename(columns={'act_symbol':'key','ex_date':'date'})
    new=new[new.key.isin(series())&(new.key<'M')].copy()
    new.date=pd.to_datetime(new.date)
    cal=days('USA')
    for j in range(0,len(new),16):
        h=new.sort_values(['date','key']).iloc[j:j+16]
        i=cal.get_indexer(h.date)
        assert i.min()>0
        dt=sorted(set(cal[i].union(cal[i-1]).strftime('%Y-%m-%d')))
        keys=sorted(set(h.key))
        targets['newpair_'+str(j)]=query(f"SELECT * FROM ohlcv WHERE date IN {quote(dt)} AND act_symbol IN {quote(keys)}")
    fetch_slow(targets,'final_prices',3)
