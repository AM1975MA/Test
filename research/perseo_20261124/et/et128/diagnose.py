"""Exploratory normalization, concentration and reconciliation after ET128."""
from evaluate import *
def verify():
    res=[];met=[];a=rd(out/'all.csv')
    for m in M:
        nav=read(m,'nav').set_index('date')
        assert nav.index.is_monotonic_increasing and nav.index.is_unique
        v=nav.loc['2022':];r=v.pct_change().iloc[1:]
        yrs=(pd.Timestamp(v.index[-1])-pd.Timestamp(v.index[0])).days/365.2425
        a1=a[a.market==m].set_index('key')
        f=read(m,'orders')
        assert set(f.key)==set(a1.index)
        for key,o in f.groupby('key'):
            y=a1.loc[key];p=y.plan
            tx=o[o.date>='2022'];assert len(tx)==y.orders and abs(tx.fee.sum()-y.fees)<1e-6
            assert np.isclose(y.cagr,100*((v[key].iat[-1]/v[key].iat[0])**(1/yrs)-1))
            assert np.isclose(y.vol,100*r[key].std()*np.sqrt(252))
            assert np.isclose(y.dd,100*(v[key]/v[key].cummax()-1).min())
            assert ((tx.fee-(1+abs(tx.notional)*(.003 if y.scenario in ['joint','cost'] else .0015))).abs()<1e-8).all()
            if y.scenario!='base' or y.reentry!='shock' or y.stop not in ['vol','tail']:continue
            for b in dict.fromkeys([p+'-fixed-shock-base','UNICA-fixed-shock-base',p+'-off-shock-base']):
                target=min(r[key].std(),r[b].std())
                def scale(x):
                    factor=target/x.std();x=x*factor
                    capital=np.r_[1,(1+x).cumprod()]
                    return factor,100*(capital[-1]**(1/yrs)-1),100*(capital/np.maximum.accumulate(capital)-1).min()
                s,g,d=scale(r[key]);su,gu,du=scale(r[b])
                res.append([m,p,y.stop,b,100*target*np.sqrt(252),s,g,d,su,gu,du,g-gu])
        l=read(m,'local');cb=rd(out/'events.csv')
        for (p,d),g in l[l.valid].groupby(['plan','stop']):
            rep=cb[(cb.market==m)&(cb.plan==p)&(cb.stop==d)].iloc[0]
            assert abs((g.raw_bp-g.cost_bp).mean()-rep.net_bp)<1e-8
            if d not in ['vol','tail']:continue
            fixed=l[(l.plan==p)&(l.stop=='fixed')&l.valid]
            tt=g[['ticker','date','net_bp']].merge(fixed[['ticker','date','net_bp']],on=['ticker','date'],validate='1:1')
            dt=tt.net_bp_x-tt.net_bp_y;by=dt.groupby(tt.ticker).sum()
            best=by.idxmax();other=dt[tt.ticker!=best]
            met.append([m,p,d,len(dt),dt.mean(),dt.nsmallest(len(dt)-3).mean(),best,by.max(),len(other),other.mean()])
    write(pd.DataFrame(res,columns='market plan stop comparison target_vol scale cagr dd scale_ref cagr_ref dd_ref dcagr'.split()),'matched')
    write(pd.DataFrame(met,columns='market plan stop n delta_bp without3_bp best_line best_sum_bp other_n other_delta_bp'.split()),'sensitivity')
if __name__=='__main__':verify()
