from collect import *
def fast():
    a=pd.read_csv(D/'split_prices.csv',parse_dates=['effective']).query('scale_unresolved').sort_values('effective')
    dates=days('USA')
    out={}
    for i in range(0,len(a),10):
        g=a.iloc[i:i+10]
        ks=sorted(set(g.key)|set(g.after_key)|set(g.before_key))
        pos=dates.get_indexer(g.effective)
        dt=sorted({str(j.date()) for v in pos for j in dates[v-3:v+3]})
        assert len(ks)*len(dt)<950
        out['short_'+str(i)]=query(f"SELECT * FROM ohlcv WHERE date IN {quote(dt)} AND act_symbol IN {quote(ks)}")
    fetch_slow(out,'short',2,80)
if __name__=='__main__':fast()
