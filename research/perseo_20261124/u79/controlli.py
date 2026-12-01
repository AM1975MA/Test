"""Calendar, common-instrument and trading-cost diagnostics. No new order is generated."""
from pathlib import Path
import numpy as np
import pandas as pd
from diagnosi import HERE, PROJ, MARKETS, REFERENCE, LAST, block_indices, export, summary_nav, account

def archive(m):
    base = PROJ/'u76/results'/m
    quotes = np.load(Path('work76')/f'{m}_quotes.npz')
    op = pd.DataFrame(quotes['O'],columns=quotes['names'],index=pd.DatetimeIndex(quotes['dates']))
    close = pd.DataFrame(quotes['C'],columns=op.columns,index=op.index)
    quotes.close()
    tables = pd.concat([pd.read_csv(x,parse_dates=['date','known','score_date']) for x in sorted(base.glob('CANDIDATI_20*.csv.gz'))])
    groups = {day:t.set_index('ticker') for day,t in tables.groupby('date')}
    return base,op,close,groups


def common_scores(eu,tr):
    _,op,_,groups_eu=eu
    groups_tr=tr[-1]
    mapping=pd.read_csv(PROJ/'u59/results/RACCORDO_ISIN.csv.gz').set_index('isin').symbol
    assert mapping.is_unique and mapping.index.is_unique
    clocks_eu={d.to_period('M'):d for d in groups_eu}
    clocks_tr={d.to_period('M'):d for d in groups_tr}
    months=sorted(clocks_eu)
    rows=[]
    for month,nxt in zip(months,months[1:]):
        if month not in clocks_tr or nxt not in clocks_tr:
            continue
        de,dt=clocks_eu[month],clocks_tr[month]
        start=op.index[op.index.searchsorted(max(de,dt))]
        end=op.index[op.index.searchsorted(max(clocks_eu[nxt],clocks_tr[nxt]))]
        e,t=groups_eu[de],groups_tr[dt]
        assert e.score_date.max()<start and t.score_date.max()<start
        se=e.loc[e.eligible,'score'].dropna()
        st=t.loc[t.eligible,'score'].dropna().rename(index=mapping)
        names=se.index.intersection(st.index)
        if len(names)<10:
            continue
        y=(op.loc[end,names]/op.loc[start,names]-1).dropna()
        if len(y)<10:
            continue
        row=dict(month=str(month),start=start,end=end,candidates=len(names),evaluated=len(y))
        for label,s in [('eu',se[names]),('tr',st[names])]:
            pair=s.nlargest(2)
            assert len(s.nlargest(2,keep='all'))==2
            yy=y.reindex(pair.index)
            row['ic_'+label]=s.reindex(y.index).corr(y,method='spearman')
            row['top2_pct_'+label]=y.rank(pct=True).reindex(pair.index).mean(skipna=False)
            row['return_'+label]=yy.mean(skipna=False)
        row['score_agreement']=se[names].corr(st[names],method='spearman')
        rows.append(row)
    export(rows,'STRUMENTI_COMUNI.csv')
    d=pd.DataFrame(rows).set_index('month')
    periods=pd.period_range(months[0],months[-2],freq='M').astype(str)
    d=d.reindex(periods)
    report=[]
    for metric in ('ic','top2_pct','return'):
        diff=(d[metric+'_tr']-d[metric+'_eu']).to_numpy()
        lo,hi=np.nanquantile(np.nanmean(diff[block_indices(len(diff))],axis=1),[.025,.975])
        report.append(dict(metric=metric,months=np.isfinite(diff).sum(),eu=d[metric+'_eu'].mean(),
                           tr=d[metric+'_tr'].mean(),delta=np.nanmean(diff),lo=lo,hi=hi))
    export(report,'CONFRONTO_COMUNE.csv')


def calendar_test(eu):
    _,op,close,groups=eu
    days=list(groups)+[LAST]
    rows=[]
    for day,end in zip(days,days[1:]):
        t=groups[day]
        original=t.score.where(t.eligible).dropna()
        if len(original)>=10:
            continue
        # Diagnostic on flagged dates only. Eligibility uses either of the last two actual
        # panel sessions; a security without an entry opening remains in cash for that slot.
        recent=close.loc[close.index<day].tail(2)
        assert t.known.max()==recent.index[-1] and t.score_date.max()<day
        pool=t.score.where(recent.gt(0).any()).dropna()
        assert len(pool.nlargest(2,keep='all'))==2 and len(original.nlargest(2,keep='all'))==2
        a,b=original.nlargest(2).index,pool.nlargest(2).index
        marked=op.loc[end].fillna(close.loc[close.index<end].ffill().iloc[-1])
        y=(marked/op.loc[day]-1).where(op.loc[day].gt(0),0.)
        rows.append(dict(start=day,end=end,scores=t.score.count(),eligible=len(original),two_session_eligible=len(pool),
                         original='|'.join(a),alternative='|'.join(b),original_return=y[a].mean(skipna=False),
                         alternative_return=y[b].mean(skipna=False),new_pair_observed=op.loc[day,b].gt(0).all()))
    export(rows,'CALENDARIO_EU.csv')


def cost_test(m):
    base=PROJ/'u76/results'/m
    orders=pd.read_csv(base/'ORDINI.csv.gz',parse_dates=['date']).query("method=='U76' and bps==15")
    nav=account(base,15)
    next_nav=nav.shift(-1).dropna()
    fees=orders.groupby('date').cost.sum().reindex(next_nav.index,fill_value=0)
    gross=(next_nav+fees)/nav.loc[next_nav.index]
    years=(nav.index[-1]-nav.index[0]).days/365.25
    cagr=summary_nav(nav)['cagr']
    return dict(market=m,cagr_net=cagr,gross_same_orders=np.expm1(np.log(gross).sum()/years),
                direct_fees=fees.sum(),stops=orders.kind.eq('stop').sum(),orders=len(orders),
                avg_annual_turnover_abs=(orders.groupby('date').notional.apply(lambda x:x.abs().sum())/nav).sum()/years)


def tracking_outcomes():
    measures = []
    with np.load(Path('work76/USA_quotes.npz')) as z:
        us = pd.DataFrame(z['O'], index=pd.DatetimeIndex(z['dates']), columns=z['names'])
    for market in ('EU','TR'):
        base = PROJ/'u76/results'/market
        plans = pd.read_csv(base/'PIANI_15.csv',parse_dates=['date']).set_index('date')
        with np.load(Path('work76')/f'{market}_quotes.npz') as z:
            local = pd.DataFrame(z['O'],index=pd.DatetimeIndex(z['dates']),columns=z['names'])
        for day,end in zip(plans.index,plans.index[1:]):
            plan = plans.loc[day]
            start_us,end_us = us.index[us.index.searchsorted([day,end])]
            u = us.loc[end_us]/us.loc[start_us]-1
            r = local.loc[end]/local.loc[day]-1
            for source,chosen,reason in [('us_a','first','reason_a'),('us_b','second','reason_b')]:
                # Relative to each market's benchmark, neither is an FX rate.
                origin = u[plan[source]]-u[REFERENCE['USA']]
                dest = r[plan[chosen]]-r[REFERENCE[market]]
                measures.append(dict(market=market,start=day,end=end,us_start=start_us,us_end=end_us,
                                     reason=plan[reason],source=plan[source],chosen=plan[chosen],
                                     source_excess=origin,destination_excess=dest,residual=dest-origin))
    detail = pd.DataFrame(measures)
    export(detail,'REPLICA_MENSILE.csv')
    v = detail.dropna(subset=['residual']).groupby(['market','reason'])
    summary = v.agg(slots=('residual','size'),source_excess=('source_excess','mean'),
                    destination_excess=('destination_excess','mean'),residual=('residual','mean'))
    export(summary.reset_index(),'REPLICA.csv')


if __name__=='__main__':
    eu,tr=archive('EU'),archive('TR')
    common_scores(eu,tr)
    calendar_test(eu)
    tracking_outcomes()
    export([cost_test(m) for m in MARKETS],'COSTI.csv')
