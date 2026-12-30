"""Common-date, common-universe and liquidity diagnostics. Never changes the trained forecasts."""
import numpy as np,pandas as pd,json
from pathlib import Path
from scipy.stats import t as student
from noise_g import LEVELS, green
from models import names,holm
from evaluate_f import stats
from panel_g import views
P=Path('private')
R=Path('results')
BASE=1000000
G=['market','view','H']
S=G+['adv']
I=['sid','asset']
def vals(z):
    return dict(zip(['n','rank_ic','icir','hit','se','t','p'],stats(z)))
def dateseries(a):
    x=a.dropna(subset=['fwd','mix_resid','refscore'])
    g=x.groupby('sid',sort=True)
    ok=(g.size()>=10)&(g.size()>=.8*a.groupby('sid').size())
    fields=['mix_resid','refscore','fwd']
    r=g[fields].rank()
    z=r-r.groupby(x.sid).transform('mean')
    k=z.pow(2).groupby(x.sid).sum().pow(.5)
    ic=z.mul(z.fwd,axis=0).groupby(x.sid).sum().div(k).div(k.fwd,axis=0).fillna(0)
    return ic.loc[ok.reindex(ic.index).fillna(False)]
def scores(m,v,h,level):
    a=pd.read_parquet(P/str(level)/f'{m}_{v}_{h}_scores.parquet',columns=I+['used','fwd','mix_resid'])
    a['asset']=a.asset.astype(str)
    assert not a.duplicated(I).any()
    return a
def intersection(b,m,v,h,lev):
    a=scores(m,v,h,lev)
    c=a[a.used].merge(b[b.used][I+['mix_resid','fwd']],on=I,how='inner',validate='1:1',suffixes=['','_base'])
    np.testing.assert_allclose(c.fwd,c.fwd_base,equal_nan=True)
    r=dateseries(c.rename(columns={'mix_resid_base':'refscore'}))
    q=vals(r.mix_resid-r.refscore)
    return dict(common_n=q['n'],common_ic=r.mix_resid.mean(),common_ic_base=r.refscore.mean(),common_delta=q['rank_ic'],common_t=q['t'],common_p=q['p'])
def xlm_load():
    x=pd.read_parquet(P/'xlm.parquet')
    x['month']=x.period_end.dt.to_period('M').dt.to_timestamp('M')
    assert not x.duplicated(['asset','month']).any()
    return x
def add_xlm(q,m,x):
    if m=='USA':
        return q.assign(xlm=np.nan,explicit=False)
    months=pd.DatetimeIndex(pd.read_csv('results/xlm_files.csv').period_end).to_period('M').to_timestamp('M')
    assert len(months)==83 and months.is_monotonic_increasing
    j=(months+pd.Timedelta(days=32)).searchsorted(q.date,side='right')-1
    assert (j>=0).all()
    q['month']=months[j]
    assert (q.date-q.month).dt.days.between(32,100).all()
    return q.merge(x[['month','asset','xlm','explicit']],on=['month','asset'],how='left',validate='m:1')
def median(x):
    return x.median() if x.count() else np.nan
def cost(z,m):
    ch=z.cost_1x_bps
    ex=z.explicit.eq(True)
    n=len(z)
    vx=z.xlm.notna()
    avg=ch.mean()
    return dict(rows=n,dates=z.sid.nunique(),assets=z.asset.nunique(),median_adv=median(z.adv21),
        median_participation_pct=median(100*1000/z.adv21),p95_participation_pct=(100*1000/z.adv21).quantile(.95),
        spread_observations=ch.count(),coverage=ch.count()/n if n else np.nan,
        floor_share=z.negative_estimate[ch.notna()].mean(),median_spread_bp=median(z.spread_bps),
        cost_p90_bp=ch.quantile(.9),cost_mean_bp=avg,cost_1x_bp=median(ch),cost_2x_bp=median(2*ch),cost_3x_bp=median(3*ch),
        xlm_n=vx.sum(),xlm_cover=vx.mean() if m!='USA' else np.nan,xlm_median_bp=median(z.xlm),
        xlm_p90_bp=z.xlm.quantile(.9),xlm_explicit_n=ex.sum(),xlm_explicit_bp=median(z.xlm[ex]),
        xlm_joint_bp=median(z.xlm[ch.notna()]),proxy_joint_bp=median(z.spread_bps[vx]),both=(vx&ch.notna()).sum())
def thresholds(m,v,h,ic,features,coverage,x):
    b=scores(m,v,h,BASE)
    benchmark=ic[ic.adv.eq(BASE)].set_index('sid')
    sel=coverage[coverage.adv.eq(BASE)]
    cut=sel.set_index('sid').n
    for lev in LEVELS:
        key=dict(market=m,view=v,H=h,adv=lev)
        g=ic[ic.adv.eq(lev)].set_index('sid')
        dates=g.index.intersection(benchmark.index)
        vs=g.loc[dates,'mix_resid']
        base=benchmark.loc[dates,'mix_resid']
        s=vals(vs-base)
        for k in names:
            z=vals(g[k])
            delta=vals(g[k]-g.mom63)
            signals.append(dict(**key,score=k,**z,delta=delta['rank_ic'],t_delta=delta['t'],p_delta=delta['p'],official=False))
        common=intersection(b,m,v,h,lev)
        pairrows.append(dict(**key,compared=len(dates),ic=vs.mean(),base_ic=base.mean(),delta=s['rank_ic'],
            se=s['se'],t=s['t'],p=s['p'],**common))
        w=coverage[coverage.adv.eq(lev)].set_index('sid')
        assert w.index.equals(cut.index)
        cols=['sid','asset','date','adv21','cost_1x_bps','negative_estimate','spread_bps']
        z=features[lev]
        z=z[z.view.eq(v)&z.sid.isin(w.index)][cols].copy()
        data=scores(m,v,h,lev)
        z=z.merge(data[I+['mix_resid','used']],on=I,how='left',validate='1:1')
        z=add_xlm(z,m,x)
        assert np.all(z.adv21>=lev)
        # Signal coverage is distinct from cost coverage. No future outcome required.
        valid=z.mix_resid.notna()
        z['top']=valid&(z.groupby('sid').mix_resid.rank(ascending=False,method='first')<=10)
        assert z.top.sum()==10*z.loc[valid,'sid'].nunique()
        sub=features[BASE]
        ref=sub[sub.view.eq(v)&sub.sid.isin(cut.index)][I]
        z['shared']=pd.MultiIndex.from_frame(z[I]).isin(pd.MultiIndex.from_frame(ref))
        counts=z.groupby('sid').shared.sum()
        # If fewer than ten candidates, use membership (features not computed).
        a=members[lev]
        a=a[(a.view==v)&a.sid.isin(w.index)]
        p=a.groupby('sid').size().reindex(w.index,fill_value=0)
        n=a[a.keep].groupby('sid').size().reindex(w.index,fill_value=0)
        aa=a.loc[a.keep,I]
        ref=members[BASE]
        merged=aa.merge(ref.loc[(ref.view==v)&ref.keep,I],on=I,validate='1:1')
        both=merged.groupby('sid').size().reindex(w.index,fill_value=0)
        j=both/(n+cut-both)
        assert (n[n>=10]==w.loc[n>=10,'n']).all()
        assert (z.groupby('sid').size().reindex(n[n>=10].index)==n[n>=10]).all()
        assert np.all(p>=n)
        breadth.append(dict(**key,sched=len(w),scored=len(g),breadth_skip=w.status.eq('breadth').sum(),train_skip=w.status.eq('train').sum(),
             no_label=w.status.eq('coverage').sum(),pre=p.median(),post=n.median(),min_post=n.min(),mean_post=n.mean(),
             common_mean=both.mean(),new_mean=(n-both).mean(),lost_mean=(cut-both).mean(),jaccard=j.mean(),
             assets=a.loc[a.keep,'asset'].nunique(),candidates=n.sum(),missing_labels=1-w.observed.sum()/w.n.sum(),
             above_1M_fraction=z.adv21.ge(BASE).mean()))
        # Direct date costs, eligible names (breadth >=10), same dates as ranking, ranked 10, by membership.
        top=z[z.top]
        for tag,u in [('pool',z),('top10',top),('common',z[z.shared]),('added',z[~z.shared]),('added_top10',top[~top.shared])]:
            costs.append(dict(**key,subset=tag,**cost(u,m)))
        dates_top=top.assign(nonshared=~top.shared).groupby('sid').agg(n=('asset','size'),observed=('cost_1x_bps','count'),cost=('cost_1x_bps','mean'),
                xlm_n=('xlm','count'),xlm=('xlm','mean'),new=('nonshared','sum'))
        tops.append(dates_top.reset_index().assign(**key))
        d=z.groupby('sid').agg(cov=('cost_1x_bps','count'),p50_cost=('cost_1x_bps','median'),xlm_cov=('xlm','count'),p50_xlm=('xlm','median'))
        daily.append(w.join(d).assign(pre=p,post=n,common=both,jaccard=j,adv=lev).reset_index())
def main(market):
    global signals,pairrows,breadth,costs,daily,members,tops
    green()
    signals=[];pairrows=[];breadth=[];costs=[];daily=[];tops=[]
    whole=[];missing=[];logs=[]
    x=xlm_load()
    for m in [market]:
        print(m,flush=True)
        a=[];c=[];features={};members={}
        for lev in LEVELS:
            path=P/str(lev)
            a.append(pd.read_parquet(path/(m+'_ic.parquet')).assign(adv=lev))
            c.append(pd.read_csv(path/(m+'_coverage.csv')).assign(adv=lev))
            logs.append(pd.read_csv(path/(m+'_folds.csv')).assign(adv=lev))
            f=pd.read_parquet(path/(m+'_features.parquet'),columns=['view','sid','asset','date','adv21','cost_1x_bps','negative_estimate','spread_bps'])
            f.asset=f.asset.astype(str)
            features[lev]=f
            k=pd.read_parquet(path/(m+'_members.parquet'),columns=['sid','asset','view','keep'])
            k.asset=k.asset.astype(str)
            members[lev]=k
        whole.append(pd.concat(a,ignore_index=True));missing.append(pd.concat(c,ignore_index=True))
        for v in views:
            for h in [5,21]:
                filt=lambda g:g[g.view.eq(v)&g.H.eq(h)]
                thresholds(m,v,h,filt(whole[-1]),features,filt(missing[-1]),x)
        f=P/('part_'+m)
        if not f.exists(): f.mkdir()
        whole[-1].to_parquet(f/'ic.parquet',index=False)
        pd.concat(logs,ignore_index=True).to_parquet(f/'logs.parquet',index=False)
        pd.concat(daily,ignore_index=True).to_parquet(f/'daily.parquet',index=False)
        pd.concat(tops,ignore_index=True).to_parquet(f/'tops.parquet',index=False)
        for tag,lst in [('signals',signals),('pairrows',pairrows),('costs',costs),('breadth',breadth)]:
            pd.DataFrame(lst).to_parquet(f/(tag+'.parquet'),index=False)
def merge():
    green()
    def read(tag):
        return [pd.read_parquet(P/('part_'+m)/(tag+'.parquet')) for m in ['TR','EU','USA']]
    whole,logs,daily,tops=[read(tag) for tag in ['ic','logs','daily','tops']]
    signals,pairrows,costs,breadth=[pd.concat(read(tag),ignore_index=True) for tag in ['signals','pairrows','costs','breadth']]
    full=pd.concat(whole,ignore_index=True)
    full.to_parquet(P/'ic.parquet',index=False)
    full.assign(year=full.date.dt.year).groupby(S+['year'])[names].mean().reset_index().to_csv(R/'years.csv',index=False)
    pd.concat(logs,ignore_index=True).to_csv(R/'folds.csv',index=False)
    pd.concat(daily,ignore_index=True).to_parquet(P/'daily.parquet',index=False)
    pd.concat(tops,ignore_index=True).to_parquet(P/'top_costs.parquet',index=False)
    b=pd.DataFrame(breadth)
    b.to_csv(R/'breadth.csv',index=False)
    c=pd.DataFrame(costs)
    c.to_csv(R/'costs.csv',index=False)
    u=pd.DataFrame(signals)
    v=u.score.ne('mom63')
    assert v.sum()==360
    for col in ['p','p_delta']:u.loc[v,col+'_holm']=holm(u.loc[v,col].fillna(1),360)
    u['nominal']=v&u.t.gt(2)&u.delta.gt(0)
    u.to_csv(R/'signal.csv',index=False)
    u.to_json(R/'signal.json',orient='records',indent=2)
    a=pd.DataFrame(pairrows)
    k=a.adv.ne(BASE)
    assert k.sum()==48
    for field in ['p','common_p']:a.loc[k,field+'_holm']=holm(a.loc[k,field].fillna(1),48)
    a.to_csv(R/'paired.csv',index=False)
    out=b.merge(u[u.score=='mix_resid'],on=S,validate='1:1').merge(a[S+['compared','delta','t','p_holm','common_n','common_delta','common_p_holm']].rename(
        columns={'delta':'diff_vs_1m','t':'t_vs_1m','p_holm':'p_holm_vs_1m'}),on=S,validate='1:1')
    for sub in ['pool','top10']:
        cols=['coverage','floor_share','cost_1x_bp','cost_2x_bp','cost_3x_bp','cost_p90_bp','xlm_cover','xlm_median_bp','xlm_explicit_bp','median_participation_pct']
        y=c[c.subset==sub][S+cols].rename(columns={s:sub+'_'+s for s in cols})
        out=out.merge(y,on=S,validate='1:1')
    out.to_csv(R/'comparison.csv',index=False)
    out.to_json(R/'comparison.json',orient='records',indent=2)
if __name__=='__main__':
    import sys
    for target in sys.argv[1:]:
        if target=='merge':merge()
        else:main(target)
