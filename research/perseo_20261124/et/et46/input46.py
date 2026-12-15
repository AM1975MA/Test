"""Recreate monthly data from private Bigdata.com exports. Usage: python input46.py ../private46"""
from pathlib import Path
import pandas as pd,numpy as np,sys,hashlib
ROOT=Path(__file__).resolve().parent
P=ROOT.parent
G={'GEO':['eem','asia','japan','pacific'],'BON':['hy','ig','tips'],'FXM':['euro','yen','metals'],'STY':['value','mom','lowvol']}
F=sum(G.values(),[])
B=['tips','metals']+G['STY']
E=[v for v in F if v not in B]
def write(a,n):pd.DataFrame(a).to_csv(ROOT/'out'/(n+'.csv'),index=False,float_format='%.15g')
def read(n):return pd.read_csv(ROOT/'out'/(n+'.csv'),float_precision='round_trip')
def features(x,y):
    return [x.EEM-x.SPY,x.AAXJ-x.SPY,x.EWJ-x.SPY,x.EPP-x.SPY,x.HYG-x.LQD,x.LQD-x.IEF,x.TIP-x.IEF,y.EURUSD,y.USDJPY,x.DBB-x.GLD,x.IWD-x.IWF,x.MTUM-x.SPY,x.SPLV-x.SPY]
def compute(path):
    def inp(n):return pd.read_csv(path/(n+'.csv'),parse_dates=['date'],index_col='date',float_precision='round_trip')
    c=inp('closes').join(inp('aaxj'),how='left')
    fx=inp('fx')
    d=pd.concat([inp('dividends'),inp('aaxjd').rename(columns={'symbol':'ticker'})[['ticker','adjDividend']]]).reset_index()
    assert c.shape==(1760,15) and fx.shape==(1760,2) and fx.index.equals(c.index) and c.index.is_unique and c.index.is_monotonic_increasing
    assert (c>0).all().all() and (fx>0).all().all() and d.date.isin(c.index).all() and (d.adjDividend>0).all()
    assert len(d)==581 and d.duplicated(['date','ticker']).sum()==3 and not d.duplicated().any()
    div=d.pivot_table(index='date',columns='ticker',values='adjDividend',aggfunc='sum').reindex_like(c).fillna(0.)
    r=np.log((c+div)/c.shift());raw=np.log(c/c.shift());f=np.log(fx/fx.shift())
    ar=np.load(P/'et20/dati/USA.npz')
    other=pd.DataFrame(ar['close'],columns=ar['names'],index=pd.DatetimeIndex(ar['dates'])).reindex_like(c)
    v=np.log(other/other.shift())
    assert set(other.dropna(axis=1,how='all').columns)==set('DBB GLD IEF IWD IWF MTUM SPLV SPY TIP'.split())
    plans=pd.read_csv(P/'et40/out/context.csv')
    audit=[]
    for t in list(c)+list(fx):
        instruments=t in c
        weekly=r[t] if instruments else f[t]
        gap=(r[t]-v[t]).abs() if instruments else pd.Series(dtype=float)
        match=gap.notna().any()
        audit.append(dict(symbol=t,first=c.index.min(),last=c.index.max(),count=weekly.count()+1,distributions=int((d.ticker==t).sum()),matches=int(gap.count()),correlation=r[t].corr(v[t]) if match else np.nan,avg_gap_bps=gap.mean()*1e4,max_gap_bps=gap.max()*1e4,worst_date=gap.idxmax() if match else None,day_abs_max=weekly.abs().max(),direct_match=int((plans.fav.eq(t)|plans.other.eq(t)).sum())))
    write(audit,'quality')
    rv,cv,fv=[x.rolling(21).sum() for x in (r,raw,f)]
    out=[]
    for date in sorted(plans.date.unique()):
        dt=pd.Timestamp(date);i=c.index.searchsorted(dt)-1
        assert i>23 and c.index[i]<dt and (i+1==len(c) or c.index[i+1]>=dt)
        assert (dt-c.index[i]).days<=5
        row=dict(date=date,close=c.index[i],fx=c.index[i-1],lag_fx=c.index[i-2],first_price=c.index[i-21])
        for prefix,j,arr in [('',i,rv),('rn_',i,cv),('lag_',i-1,rv)]:
            x=arr.iloc[j];y=fv.iloc[j-1];vals=features(x,y)
            past=c.loc[c.index<dt].iloc[:j+1]
            alt=np.log((past+div.loc[past.index])/past.shift()).tail(21).sum() if prefix!='rn_' else np.log(past.iloc[-1]/past.iloc[-22])
            pastfx=fx.loc[fx.index<dt].iloc[:j]
            yalt=np.log(pastfx.iloc[-1]/pastfx.iloc[-22])
            np.testing.assert_allclose(vals,features(alt,yalt),atol=1.e-12,rtol=0.)
            row.update(dict(zip([prefix+k for k in F],vals)))
        out.append(row)
    write(out,'signals')
    assert read('signals').shape==(169,44)
    joined=plans.merge(read('signals'),on='date',validate='many_to_one')
    assert (joined.USA_latest==joined.close).all()
    write([dict(file=n,sha256=hashlib.sha256((path/n).read_bytes()).hexdigest()) for n in ['closes.csv','dividends.csv','fx.csv','aaxj.csv','aaxjd.csv']],'input_hashes')
    print(read('quality').round(5).to_string(index=False))
if __name__=='__main__':compute(Path(sys.argv[1]))
