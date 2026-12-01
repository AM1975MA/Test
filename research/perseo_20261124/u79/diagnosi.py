"""Descriptive attribution and paired diagnostic tests on already archived Perseo signals."""
from pathlib import Path
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
PROJ = HERE.parent
OUT = HERE / 'results'
MARKETS = ['USA', 'EU', 'TR']
# Reference series used only to describe markets, never to choose holdings.
REFERENCE = {'USA':'SPY', 'EU':'SXR8.DE', 'TR':'IE00B5BMR087'}
LAST = pd.Timestamp('2026-11-13')


def export(rows, name):
    pd.DataFrame(rows).to_csv(OUT / name, index=False, float_format='%.10g')


def statistic(vals, annualization):
    v = np.asarray(vals)
    return np.expm1(np.log1p(v).sum()*annualization)


def block_indices(n):
    rng = np.random.default_rng(7901)
    starts = rng.integers(0,n,(10000,(n+5)//6))
    return ((starts[:,:,None] + np.arange(6)) % n).reshape(10000,-1)[:,:n]


def account(directory, fee):
    n = pd.read_csv(directory / 'NAV.csv.gz', parse_dates=['date'])
    return n.query("method=='U76' and bps==@fee").set_index('date').nav


def summary_nav(n):
    return {'cagr':(n.iloc[-1]/n.iloc[0])**(365.25/(n.index[-1]-n.index[0]).days)-1,
            'maxdd':(n/n.cummax()-1).min(),'total':n.iloc[-1]/n.iloc[0]-1}


def exact_mean(series, names):
    # Repeated slots retain their intended portfolio weights.
    v = series.reindex(names)
    return v.mean() if len(v) and v.notna().all() else np.nan


def data_market(m):
    base = PROJ/'u76/results'/m
    plan = pd.read_csv(base/'PIANI_15.csv',parse_dates=['date','known','score_date']).set_index('date')
    cand = pd.concat([pd.read_csv(x,parse_dates=['date']) for x in sorted(base.glob('CANDIDATI_20*.csv.gz'))])
    groups = {d:g.set_index('ticker') for d,g in cand.groupby('date')}
    with np.load(Path('work76')/f'{m}_quotes.npz') as z:
        o = pd.DataFrame(z['O'],columns=z['names'],index=pd.DatetimeIndex(z['dates']))
        close = pd.DataFrame(z['C'],columns=o.columns,index=o.index)
    mark = o.fillna(close.ffill().shift())
    nav = account(base,15)
    core = pd.read_csv(base/'NAV.csv.gz',parse_dates=['date']).query("method=='CORE_CORRETTO' and bps==15").set_index('date').nav
    nav30 = account(base,30)
    days = list(plan.index)+[LAST]
    rows = []
    for day, end in zip(days,days[1:]):
        p = plan.loc[day]
        assert p.score_date < day and p.known < day
        c = groups[day]
        eligible = c[c.eligible & c['rank'].notna()].sort_values('rank')
        assert len(eligible)>=2 and eligible['rank'].iloc[1]==2
        if len(eligible)>=10:
            assert eligible['rank'].iloc[9]==10
        ret = (o.loc[end]/o.loc[day]-1).replace([np.inf,-np.inf],np.nan)
        y = ret.reindex(eligible.index).dropna()
        pct = y.rank(pct=True)
        short = list(eligible.index[:10])
        local = short[:2]
        route = [p['first'],p['second']]
        # For paper selection, generalize missing openings to no new capital invested.
        # Mark exit at last known close if the next opening is missing.
        paper = (mark.loc[end]/o.loc[day]-1).where(o.loc[day].gt(0),0.)
        ranked = y.reindex(short)
        obs = ranked.dropna()
        oracle = y.nlargest(2)
        within = obs.nlargest(2)
        local_r = exact_mean(paper,local)
        routed_r = exact_mean(paper,route)
        fallback_r = paper.get(p.fallback,0.) if pd.notna(p.fallback) else 0.
        raw_r = .5*(routed_r+fallback_r) if p.both_failed else routed_r
        ids = eligible.index
        rows.append(dict(market=m,start=day,end=end,complete=end!=LAST,
            candidates=len(c),eligible=len(eligible),any_eligible=int(c.eligible.sum()),
            evaluated=len(y),scored_outcomes_missing=len(eligible)-len(y),
            top10_missing=int(ranked.isna().sum()),local_missing=int(ret.reindex(local).isna().sum()),
            pair_missing=int(ret.reindex(route).isna().sum()),
            proxies=int(p.reason_a=='proxy')+int(p.reason_b=='proxy'),reserve_fraction=p.reserve_fraction,
            ic=eligible.loc[y.index,'score'].corr(y,method='spearman'),
            ic10=eligible.loc[obs.index,'score'].corr(obs,method='spearman') if len(obs)==10 else np.nan,
            top2_rank_percentile=exact_mean(pct,local),
            top2_of_ten=len(set(within.index)&set(local))/2 if len(obs)==10 else np.nan,
            global_winners_in_ten=len(set(oracle.index)&set(short))/2 if len(obs)==10 and len(y)>=.9*len(eligible) else np.nan,
            winners_decile_in_ten=(pct.reindex(short).dropna()>.9).mean(),
            gross_market=paper.reindex(ids).mean(),median_observed=y.median(),p90_observed=y.quantile(.9),
            p90_minus_median=y.quantile(.9)-y.median(),
            gross_top10=exact_mean(paper,short),gross_local=local_r,gross_routed=routed_r,
            gross_plan=raw_r,core=core.loc[end]/core.loc[day]-1,
            net=nav.loc[end]/nav.loc[day]-1,net30=nav30.loc[end]/nav30.loc[day]-1,
            reference=paper[REFERENCE[m]],local_names='|'.join(local),routed_names='|'.join(route),
            complete_short=len(obs)==10,max_observed=y.max(),min_observed=y.min()))
    return pd.DataFrame(rows)


def ranking_inference(months):
    full=months[months.complete]
    metrics=['ic','ic10','top2_of_ten','global_winners_in_ten','top2_rank_percentile',
             'winners_decile_in_ten','p90_minus_median','eligible','evaluated']
    values=[]
    for field in metrics:
        wide=full.pivot(index='month',columns='market',values=field).sort_index()
        for m in MARKETS:
            obs=wide[m].to_numpy()
            boot=np.nanmean(obs[block_indices(len(obs))],axis=1)
            lo,hi=np.quantile(boot,[.025,.975])
            values.append(dict(group=m,metric=field,months=np.isfinite(obs).sum(),value=np.nanmean(obs),lo=lo,hi=hi))
        for m in ('EU','TR'):
            obs=(wide[m]-wide.USA).to_numpy()
            lo,hi=np.quantile(np.nanmean(obs[block_indices(len(obs))],axis=1),[.025,.975])
            values.append(dict(group=m+'-USA',metric=field,months=np.isfinite(obs).sum(),
                               value=np.nanmean(obs),lo=lo,hi=hi))
    return values


def compare_compact():
    results=[]
    for m in MARKETS:
        for bps in (15,30):
            base=account(PROJ/'u76/results'/m,bps)
            aug=account(Path('work78/accounts/COMPACT125')/m,bps)
            assert base.index.equals(aug.index)
            dates=list(base.groupby(base.index.to_period('M')).head(1).index)+[base.index[-1]]
            a=np.log(base.loc[dates]).diff().dropna().to_numpy()
            b=np.log(aug.loc[dates]).diff().dropna().to_numpy()
            delta=b-a
            factor=365.25/(dates[-1]-dates[0]).days
            annual=lambda x:np.expm1(x*factor)
            idx=block_indices(len(a))
            boot=annual(b[idx].sum(1))-annual(a[idx].sum(1))
            lo,hi=np.quantile(boot,[.025,.975])
            row=dict(market=m,bps=bps,periods=len(a),delta_cagr=annual(b.sum())-annual(a.sum()),
                     cagr_base=annual(a.sum()),cagr_new=annual(b.sum()),maxdd_base=summary_nav(base)['maxdd'],
                     maxdd_new=summary_nav(aug)['maxdd'],low=lo,high=hi,
                     positive_10bp=int((delta>.001).sum()),negative_10bp=int((delta<-.001).sum()),
                     best_start=dates[np.argmax(delta)],best_log=delta.max(),
                     delta_without_best=annual(b.sum()-delta.max())-annual(a.sum()),
                     delta_without_best_two=annual(b.sum()-np.sort(delta)[-2:].sum())-annual(a.sum()))
            results.append(row)
    return results


def main():
    OUT.mkdir(exist_ok=True)
    monthly=pd.concat([data_market(m) for m in MARKETS],ignore_index=True)
    monthly['month']=monthly.start.dt.to_period('M').astype(str)
    assert monthly.groupby('market').size().eq(83).all()
    export(monthly,'MESI.csv')
    export(ranking_inference(monthly),'RANKING.csv')
    stage=[]
    for m,g in monthly.groupby('market'):
        annual=365.25/(g.end.max()-g.start.min()).days
        for field in ['reference','gross_market','gross_top10','gross_local','gross_routed','gross_plan','core','net','net30']:
            assert g[field].notna().all(),(m,field)
            stage.append(dict(market=m,stage=field,cagr=statistic(g[field],annual),
                              log_growth_annual=np.log1p(g[field]).sum()*annual))
    export(stage,'STADI.csv')
    export(compare_compact(),'PROMOZIONE.csv')
    controls=[]
    for m in ('EU','TR'):
        base=PROJ/'u76/results'/m
        folder=Path('work79/local')/m
        for bps in (15,30):
            nav=account(folder,bps)
            parent=account(base,bps)
            assert nav.index.equals(parent.index)
            verified=pd.read_csv(folder/'VERIFICA.csv').set_index('bps').loc[bps]
            for label,sl in [('intero',slice(None)),('recente',slice('2026-07-01',None))]:
                controls.append(dict(market=m,bps=bps,window=label,
                                     **{'local_'+k:v for k,v in summary_nav(nav.loc[sl]).items()},
                                     **{'u76_'+k:v for k,v in summary_nav(parent.loc[sl]).items()},
                                     buys_verified=verified.purchases,nav_reconciliation=verified.max_nav_error))
    export(controls,'CONTO_LOCALE.csv')


if __name__=='__main__':
    main()
