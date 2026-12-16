"""Extract only pre-plan information. No future prices or outcomes in the serialized features."""
from base04 import *
import os
ROOT=Path(os.environ['AD03_ROOT'])
def calc(p):
    p=p[-127:]
    assert p.shape==(127,2)
    lp=np.log(np.where(p>0,p,np.nan))
    r=np.diff(lp,axis=0)
    def sig(n,minimum,j):
        x=r[-n:,j];x=x[np.isfinite(x)]
        return x.std(ddof=1) if len(x)>=minimum and np.ptp(x)>0 else np.nan
    s,t=sig(63,45,0),sig(21,15,0)
    q=r[-21:,0];q=q[np.isfinite(q)]
    x=np.lib.stride_tricks.sliding_window_view(r[:,0],21)
    a=x[np.isfinite(x).all(1)]
    freq=(a.cumsum(1).min(1)<np.log(.95)).mean() if len(a)>=10 else np.nan
    draw=(lp[-1,0]-np.nanmax(lp[-63:,0]))/(s*np.sqrt(21)) if np.isfinite(s) else np.nan
    return dict(n21=len(q),n63=np.isfinite(r[-63:,0]).sum(),windows=len(a),
                lnvol=np.log(s),shock=np.log(t/s),
                downshare=(q[q<0]@q[q<0])/(q@q) if np.isfinite(t) else np.nan,underwater=draw,
                market_shock=np.log(sig(21,15,1)/sig(63,45,1)),history=freq)
def main():
    ref=old('signals')
    plans=pd.read_csv(ROOT/'et12/dati/piani.csv')
    rows=[]
    for m in M:
        with np.load(ROOT/'et12/dati/D2'/(m+'.npz')) as z:
            bm=z['bm'].item()
        with np.load(ROOT/'et20/dati'/(m+'.npz')) as z:
            dates=pd.DatetimeIndex(z['dates']);names=pd.Index(z['names']);close=z['close']
        assert dates.is_monotonic_increasing and dates.is_unique and names.is_unique
        src=plans[plans.market.eq(m)].set_index('date')
        for rec in ref[ref.market.eq(m)].itertuples():
            j=dates.get_loc(rec.date);idx=names.get_indexer([rec.fav,bm])
            assert min(idx)>=0 and j>=127
            assert dates[j-1]==pd.Timestamp(rec.cutoff)<dates[j]
            known=src.loc[rec.date,'known']
            assert pd.Timestamp(known)<dates[j]
            series=close[:,idx];f=calc(series[:j])
            series[j:]=1e14
            g=calc(series[j-127:j])
            np.testing.assert_allclose(list(f.values()),list(g.values()),atol=0,rtol=0,equal_nan=True)
            rows.append(dict(market=m,month=rec.month,date=rec.date,cutoff=rec.cutoff,
                known=known,fav=rec.fav,other=rec.other,benchmark=bm,**f))
    x=pd.DataFrame(rows)
    assert len(x)==246 and not x.duplicated(['month','market']).any()
    assert not np.isinf(x[FEATURES].to_numpy()).any()
    save(x,'signals')
    print(x.groupby('market')[['n21','n63','windows']].min())
    print('Missing per feature',x[FEATURES].isna().sum().to_dict())
if __name__=='__main__':main()
