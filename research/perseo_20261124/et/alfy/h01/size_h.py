"""Stress by hypothetical ticket size. Costs in basis points round trip."""
from shared_h import *
def size_curve(z):
    x=z[z.model].copy()
    group=COLS+['sid']
    x['ok']=x.used&x.groupby(group).gross.transform('count').eq(10)
    cov=x.spread_bps.notna()
    x['cnt']=x.groupby(group).spread_bps.transform('count')
    valid=x.ok&cov&x.cnt.ge(8)
    x['gap']=x.entry_px/x.close-1
    x['spread_floor']=x.negative_estimate.where(cov).astype(float)
    scenarios=[]
    for size in SIZES:
        y=x.copy()
        q=np.floor((size-1)/x.close)
        y['q0']=q.eq(0)
        y['use']=q*x.close/size
        y['used0']=y.use.gt(0)
        y['entry_na']=x.entry_px.isna()|x.entry_px.le(0)
        y['overrun']=(q*x.entry_px+1>size+1e-8).where(~y.entry_na&y.used0).astype(float)
        y['participation']=100*size/x.adv21
        y['larger']=y.participation.gt(.1)
        y['rounded_fees']=2e4/(q*x.close).where(y.used0)
        y['fixed_bp']=2e4/size
        y['additive']=2e4*y.sd21*np.sqrt(size/y.adv21)
        cost=friction(y.spread_bps,y.sd21,y.adv21,size)
        y['cost']=cost
        y['margin']=y.gross-y.base-cost
        y['margin10']=y.margin-.1*y.additive
        y['margin50']=y.margin-.5*y.additive
        y['gross_edge']=y.gross-y.base
        s=y.groupby(COLS).agg(orders=('asset','size'),price_na=('entry_na','sum'),zero_shares=('q0','mean'),
             integer_use=('use','mean'),over_budget=('overrun','mean'),whole_fee_bp=('rounded_fees','mean'),
             median_adv_pct=('participation','median'),max_adv_pct=('participation','max'),over_0_1=('larger','mean'),
             coverage=('spread_bps','count'),floor_fraction=('spread_floor','mean'),median_cost=('cost','median'))
        s['coverage']=s.coverage/s.orders
        s['p95_adv_pct']=y.groupby(COLS).participation.quantile(.95)
        s['p90_cost']=y.groupby(COLS).cost.quantile(.9)
        s['size']=size
        s['fee_bp']=2e4/size
        s['twice_fee_bp']=4e4/size
        a=y[valid].groupby(group).agg(gross_edge=('gross_edge','mean'),cost=('cost','mean'),margin=('margin','mean'),
              impact_scale=('additive','mean'),vol10=('margin10','mean'),vol50=('margin50','mean'))
        b=a.groupby(level=COLS).mean()
        b['n_ohlc']=a.groupby(level=COLS).size()
        b['fee2_margin']=b.margin-2e4/size
        b['fee0_margin']=b.margin+2e4/size
        c=y[y.ok].groupby(group).gross_edge.mean().groupby(level=COLS)
        b['n_all']=c.size()
        b['flat15']=c.mean()-30-2e4/size
        b['flat30']=c.mean()-60-2e4/size
        b['residual_pre_fee']=b.margin+2e4/size
        b['break_even_ticket']=2e4/b.residual_pre_fee.where(b.residual_pre_fee>0)
        scenarios.append(s.join(b).reset_index())
    w=pd.concat(scenarios,ignore_index=True)
    w.to_csv(R/'sizes.csv',index=False)
    w.to_json(R/'sizes.json',orient='records',indent=2,double_precision=12)
    # Check that both sides take the same fee. It cancels in a paid-versus-paid contrast.
    s=x[valid].copy()
    s['edge']=s.gross-s.spread_bps
    s['impact_unit']=2e4*s.sd21/np.sqrt(s.adv21)
    a=s.groupby(group)[['edge','impact_unit']].mean().unstack('adv').dropna()
    avg=a.groupby(level=KEY).mean()
    paid=[]
    for size in SIZES:
        delta=avg['edge',500000]-avg['edge',1000000]
        penalty=(avg['impact_unit',500000]-avg['impact_unit',1000000])*np.sqrt(size)
        paid.append(pd.DataFrame(dict(size=size,dates=a.groupby(level=KEY).size(),delta_costed=delta,
                                      plus_010=delta-.1*penalty,plus_050=delta-.5*penalty)).reset_index())
    pd.concat(paid,ignore_index=True).to_csv(R/'sized_pair.csv',index=False)
def timing(z):
    x=z[z.model&~z.market.eq('USA')].copy()
    g=[]
    for key,a in x.groupby(COLS):
        for scope,y in [('all',a),('EUR',a[a.ccy_observed.eq(True)]),('below',a[~a.liquid]),('above',a[a.liquid])]:
            if y.empty:continue
            u=y.dropna(subset=['am','pm'])
            s=u.am-u.pm
            d=u.groupby('sid')[['am','pm']].mean()
            g.append(dict(**dict(zip(COLS,key)),scope=scope,rows=len(y),pairs=len(u),coverage=len(u)/len(y),
                  dates=len(d),avg_am=d.am.mean(),avg_pm=d.pm.mean(),avg_diff=(d.am-d.pm).mean(),median_am=u.am.median(),
                  median_pm=u.pm.median(),median_delta=s.median(),fraction_morning_higher=s.gt(0).mean(),
                  distinct_asset_months=len(u.drop_duplicates(['month','asset'])),xlm_median=u.xlm.median()))
    pd.DataFrame(g).to_csv(R/'timing.csv',index=False)
def extremes(z):
    d=pd.read_parquet(P/'paired.parquet')
    a=d[(d.question=='threshold')&(d.test=='ohlc8')].copy()
    a['priority']=a.groupby(KEY).delta.rank(ascending=False,method='first')
    a['pessimistic']=a.groupby(KEY).delta.rank(ascending=True,method='first')
    s=a[(a.priority<=3)|(a.pessimistic<=3)]
    s.to_csv(R/'extremes.csv',index=False)
    x=z[z.model&z.spread_bps.notna()].copy()
    x['cost']=x.spread_bps+20
    x['net']=x.gross-x.cost
    x['n']=x.groupby(COLS+['sid']).net.transform('count')
    x=x.merge(a[KEY+['sid','delta','priority','pessimistic']],on=KEY+['sid'],validate='m:1')
    x['signed']=np.where(x.adv.eq(500000),1.,-1.)*x.net/x.n
    c=x.groupby(KEY+['sid','date','asset'],as_index=False).agg(contrib=('signed','sum'),delta=('delta','first'),rank=('priority','first'),
                             worst=('pessimistic','first'),adv21=('adv21','first'),names=('adv','count'),alert=('alert','max'))
    c.to_parquet(P/'attribution.parquet',index=False)
    k=c.groupby(KEY+['sid']).agg(rebuilt=('contrib','sum'),expected=('delta','first'))
    np.testing.assert_allclose(k.rebuilt,k.expected,atol=1.e-9)
    c[(c['rank']<=3)|(c.worst<=3)].sort_values(KEY+['rank','contrib']).to_csv(P/'extreme_names.csv',index=False)
    x=a.groupby(KEY).size()
    e=c.groupby(KEY+['asset']).contrib.sum().reset_index().merge(x.rename('n').reset_index(),on=KEY)
    e['per_date']=e.contrib/e.n
    e.sort_values(KEY+['per_date']).to_csv(P/'name_effects.csv',index=False)
    u=[]
    for key,v in e.groupby(KEY):
        w=v.sort_values('per_date',ascending=False)
        t=a.set_index(KEY).sort_index().loc[key].copy()
        t['year']=t.date.dt.year
        leave=(t.delta.sum()-t.groupby('year').delta.sum())/(len(t)-t.groupby('year').size())
        u.append(dict(**dict(zip(KEY,key)),total=w.per_date.sum(),ex_top_three_names=w.per_date.iloc[3:].sum(),
               ex_top_three_dates=t.nsmallest(len(t)-3,'delta').delta.mean(),without_2026=t[t.year<2026].delta.mean(),
               leave_year_min=leave.min(),leave_year_max=leave.max(),median=t.delta.median(),win=t.delta.gt(0).mean()))
    pd.DataFrame(u).to_csv(R/'robustness.csv',index=False)
if __name__=='__main__':
    control()
    z=pd.read_parquet(P/'tickets.parquet')
    size_curve(z);timing(z);extremes(z)
