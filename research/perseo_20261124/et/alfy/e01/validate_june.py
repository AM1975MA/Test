from collect import *
def additional():
    day=pd.Timestamp('2024-06-28')
    d=days('USA')
    i=d.get_loc(day)
    a=pd.read_csv(P/'selected.csv')
    sel=a[a.session.eq(str(day.date()))]
    rev=sel.revision.iloc[0]
    keys=sorted(set(sel.ticker))
    # Verify all 26 near-threshold names, not just the four observed switches.
    out={}
    for j in range(0,len(keys),5):
        ks=keys[j:j+5]
        where=f" WHERE date IN {quote(list(d[i-20:i+1].strftime('%Y-%m-%d')))} AND act_symbol IN {quote(ks)}"
        out['june_then_'+str(j)]=query("SELECT * FROM ohlcv AS OF '"+rev+"'"+where)
        out['june_now_'+str(j)]=query('SELECT * FROM ohlcv'+where)
    fetch_slow(out,'june',3,90)
if __name__=='__main__':setup();additional()
