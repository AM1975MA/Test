from common import *
from extend import query,quote,fetch_slow,fetch
import sys
D=Path('../d01/private')
def chart():
    z=pd.read_csv(D/'USA_exit_priority.csv').query('priority')
    markets={'nasdaq':'BTEC CACG CIL CSML ISDX ISEM IUSS WBND','bats':'DUDE MOHR PSMC'}
    def listing(k):return next((m for m,x in markets.items() if k in x.split()),'nyse')
    fetch({'cx_'+k:f'https://chartexchange.com/symbol/{listing(k)}-{k.lower()}/historical/' for k in z.key},'chart',3)
def scale():
    a=pd.read_csv(D/'split_prices.csv',parse_dates=['effective']).query('scale_unresolved')
    dates=days('USA')
    out={}
    for i,g in a.groupby(a.effective.dt.to_period('M')):
        ks=sorted(set(g.key)|set(g.after_key)|set(g.before_key))
        pos=dates.get_indexer(g.effective)
        left=dates[pos.min()-5].date()
        right=dates[pos.max()+4].date()
        assert len(ks)*(pos.max()-pos.min()+10)<950
        out['bar_'+str(i)]=query(f"SELECT * FROM ohlcv WHERE date BETWEEN '{left}' AND '{right}' AND act_symbol IN {quote(ks)}")
    q=pd.read_csv(D/'USA_exit_priority.csv').query('priority')
    for day in q.month.unique():
        part=q[q.month==day]
        keys=sorted(part.key.tolist())
        start=pd.Timestamp(day)-pd.Timedelta(days=43)
        end=min(pd.Timestamp(day)+pd.offsets.MonthEnd()+pd.Timedelta(days=5),END)
        out['us_'+day[:7]]=query(f"SELECT * FROM ohlcv WHERE date BETWEEN '{start.date()}' AND '{end.date()}' AND act_symbol IN {quote(keys)}")
    fetch_slow(out,'market',4,48)
def vintages():
    if Path('results/vintage.csv').exists():return
    hist=pd.read_csv(D/'USA_log.csv',parse_dates=['session'])
    hist=hist[hist.session.between('2023-01-01','2026-10-31')].sort_values('session')
    hist=hist.groupby(hist.session.dt.to_period('M')).tail(1)
    hist=hist[hist.session.dt.month.isin([3,6,9,12])]
    d=days('USA')
    x=pl.scan_parquet(Q/'USA_research.parquet').select('date','ticker','close','volume','screen_research').filter(pl.col('date')>=pd.Timestamp('2022-10-01')).sort(['ticker','date']).collect().to_pandas()
    x['sid']=d.get_indexer(x.date)
    x['value']=x.close*x.volume
    g=x.groupby('ticker',sort=False)
    x['before20']=g.value.rolling(20,min_periods=20).mean().droplevel(0).where(g.sid.diff(19).eq(19))
    x['distance']=(x.before20-1e6).abs()
    frames=[]
    out={}
    for dt,rev in zip(hist.session,hist.commit_hash):
        i=d.get_loc(dt)
        near=x[x.date.eq(d[i-1])&x.screen_research&x.before20.gt(0)].nsmallest(26,'distance').copy()
        near['session']=dt
        near['revision']=rev
        frames.append(near)
        keys=sorted(set(near.ticker)|{'SPY','ITB','GLD','AGG','QQQ','DIA','IWM','EFA','TLT','VTI'})
        support=d[i:i+1]
        where=f" WHERE date IN {quote(list(support.strftime('%Y-%m-%d')))} AND act_symbol IN {quote(keys)}" 
        out['then_'+str(dt.date())]=query("SELECT * FROM ohlcv AS OF '"+rev+"'"+where)
        out['now_'+str(dt.date())]=query('SELECT * FROM ohlcv'+where)
    pd.concat(frames).to_csv(P/'selected.csv',index=False)
    fetch_slow(out,'vintage',3,58)
if __name__=='__main__':
    setup()
    {'chart':chart,'scale':scale,'vintages':vintages}[sys.argv[1]]()
