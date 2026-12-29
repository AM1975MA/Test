from collect import *
def retrieve():
    a=pd.read_csv(P/'selected.csv',parse_dates=['session'])
    d=days('USA')
    out={}
    for dt,p in a.groupby('session'):
        if dt.month!=12 and dt!=pd.Timestamp('2026-09-30'):continue
        i=d.get_loc(dt)
        ks=sorted(set(p.nsmallest(5,'distance').ticker)|{'SPY'})
        rev=p.revision.iloc[0]
        where=f" WHERE date IN {quote(list(d[i-20:i+1].strftime('%Y-%m-%d')))} AND act_symbol IN {quote(ks)}"
        out['fullthen_'+str(dt.date())]=query("SELECT * FROM ohlcv AS OF '"+rev+"'"+where)
        out['fullnow_'+str(dt.date())]=query('SELECT * FROM ohlcv'+where)
    fetch_slow(out,'full',3,90)
if __name__=='__main__':setup();retrieve()
