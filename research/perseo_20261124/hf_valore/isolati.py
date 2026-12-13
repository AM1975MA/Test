"""One temporary change at a time from the native shadow state. Outcomes never enter forecasts."""
from valore import *
from concurrent.futures import ProcessPoolExecutor
from conto03 import Run,c

def one(m):
    sig=pd.read_csv('results/segnali.csv',parse_dates=['date'])
    r=Run(m,sig)
    archive=pd.read_pickle('tmp/archive.pkl')
    ends=archive[archive.market.eq(m)].groupby('date').end.first()
    d=pd.read_csv('results/decisioni.csv',float_precision='round_trip',parse_dates=['date'])
    n=r.native[r.native.scenario.eq('base')].set_index('date').nav
    baseline=r.trades[r.trades.scenario.eq('base')]
    rows=[]
    for row in d[d.market==m].itertuples():
        t=row.date
        stop=ends[t]
        item=dict(market=m,date=t,end=stop,eligible=row.eligible)
        if not row.eligible or pd.isna(stop):
            rows.append(item);continue
        pos=r.days.get_loc(stop)
        assert r.valid.at[t] and r.plan.loc[t:stop].iloc[:-1].eq(t).all() and r.plan.loc[stop]!=t
        flags=pd.Series(r.v.index==t,index=r.v.index)
        out=r.simulate('pari_mix','base',flags)
        assert abs(n.loc[:t]-out['nav'].loc[:t]).max()<1.e-7
        original=baseline[baseline.date<t];new=out['fills'][out['fills'].date<t]
        assert np.array_equal(original[['date','ticker','kind']].values,new[['date','ticker','kind']].values)
        assert np.max(abs(original[['notional','fee']].to_numpy()-new[['notional','fee']].to_numpy()),initial=0.)<1.e-7
        px=pd.DataFrame(out['q']['O'],index=r.days,columns=out['q']['tickers'])
        rec=c.reconcile(px,out['fills'],15)
        err=np.max(abs(rec['nav']-out['nav'].to_numpy()))
        assert err<1.e-7
        def fees(x,day):
            return x.fee[(x.date>=t)&(x.date<day)].sum()
        def gap(day):return (out['nav'][day]-n[day])/n[t]
        item.update(reconcile=err,before=gap(stop),dfees_before=(fees(out['fills'],stop)-fees(baseline,stop))/n[t])
        if pos+1<len(n):
            later=r.days[pos+1]
            item.update(next_open=later,after=gap(later),
                        dfees_after=(fees(out['fills'],later)-fees(baseline,later))/n[t])
        rows.append(item)
    return pd.DataFrame(rows)

def main():
    with ProcessPoolExecutor(3) as pool:
        frame=pd.concat(pool.map(one,M),ignore_index=True)
    d=pd.read_csv('results/decisioni.csv',parse_dates=['date'],float_precision='round_trip')
    z=frame.merge(d,on=K+['eligible'],validate='1:1')
    valid=h.labels(pd.read_pickle('tmp/archive.pkl'))
    v=valid[valid.date>=START].copy()
    count=v.groupby(v.date.dt.to_period('M')).date.transform('size')
    z=z.merge(v[K].assign(common=count.eq(3)),on=K,how='left')
    z['common']=z.common.eq(True)
    priced=z[z.after.notna()]
    chosen=priced[priced.pari_mix!=priced.pari_vol]
    out=[]
    for sample,r in [('all',priced),('common',priced[priced.common])]:
        for m,g in r.groupby('market'):
            for tag in ['prob']+EVAL:
                pick=g['pari_'+tag]
                sel=g[pick]
                rec=dict(market=m,sample=sample,arm=tag,n=len(g),chosen=len(sel),
                    positive=(g.after>0).sum(),beneficial=(sel.after>0).sum(),harmful=(sel.after<0).sum(),
                    flat=(sel.after==0).sum(),wins_missed=((g.after>0)&~pick).sum(),
                    avg_before=sel.before.mean(),avg_after=sel.after.mean(),avg_cost=sel.cost.mean(),
                    avg_actual_fees=sel.dfees_after.mean(),per_date=g.after.where(pick,0).mean())
                if tag!='prob':
                    pred=g['benefit_'+tag]
                    rec.update(avg_estimate=sel['benefit_'+tag].mean(),mse=((pred-g.after)**2).mean(),
                           mse_zero=(g.after**2).mean(),corr=pred.corr(g.after,method='spearman'))
                out.append(rec)
    summary=pd.DataFrame(out)
    save(z,'isolati',False);save(summary,'isolati_sintesi',False)
    print('Isolated valid closes',len(priced),'disagreements',len(chosen))
    print(summary.query('arm=="mix"').to_string(index=False))
if __name__=='__main__':main()
