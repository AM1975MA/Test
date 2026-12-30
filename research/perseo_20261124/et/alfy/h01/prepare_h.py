"""Attach prices, lagged iXLM and G2 outcomes only AFTER ranking, using source IDs."""
from shared_h import *
import polars as pl
def prices(us):
    tag,key=('USA','ticker') if us else ('XETRA','isin')
    name='private/'+tag+'_research_D.parquet'
    digest={r[66:]:r[:64] for r in (D/'SHA256.txt').read_text().splitlines()}[name]
    assert sha(D/name)==digest
    x=pl.read_parquet(D/name,columns=[key,'date','close','open','adv21']).rename({key:'asset'})
    assert x.unique(subset=['asset','date']).height==x.height
    return x
def add_prices(z,x,us):
    def lookup(date,col):
        q=pl.from_pandas(z[['asset',date]].rename(columns={date:'date'}))
        q=q.with_columns(pl.col('date').cast(x.schema['date']))
        return q.join(x.select(['asset','date']+col),on=['asset','date'],how='left',maintain_order='left').select(col).to_pandas()
    a=lookup('date',['close','adv21'])
    np.testing.assert_allclose(a.adv21,z.adv21,rtol=1.e-7)
    z['close']=a.close.to_numpy()
    z['entry_px']=lookup('entry',['open']).open.to_numpy()
    if us:
        u=pd.read_csv(G/'private/price_basis.csv',parse_dates=['date'])
        u=u.loc[u.unit.gt(1)].rename(columns={'ticker':'asset','date':'entry'})
        z=z.merge(u[['asset','entry','open','old_open']],how='left',on=['asset','entry'],validate='m:1')
        k=z.open.notna()
        np.testing.assert_allclose(z.loc[k,'entry_px'],z.loc[k,'old_open'])
        z.loc[k,'entry_px']=z.loc[k,'open']
        z=z.drop(columns=['open','old_open'])
    assert z.close.gt(0).all() and z.loc[z.fwd.notna(),'entry_px'].gt(0).all()
    return z
def time_cost(z):
    x=pd.read_parquet(P/'ixlm.parquet')
    x=x.rename(columns={'explicit':'ccy_observed'})
    x['month']=x.period_end.dt.to_period('M').dt.to_timestamp('M')
    dates=pd.DatetimeIndex(pd.read_csv(R/'ixlm_source.csv').period_end.astype(str)).to_period('M').to_timestamp('M')
    assert dates.equals(pd.date_range(dates[0],dates[-1],freq='ME')) and len(dates)==83
    ix=(dates+pd.Timedelta(days=32)).searchsorted(z.date,side='right')-1
    assert (ix>=0).all()
    z['month']=dates[ix]
    assert (z.date-z.month).dt.days.between(32,100).all()
    m=G/'private/xlm.parquet'
    a=pd.read_parquet(m)
    a['month']=a.period_end.dt.to_period('M').dt.to_timestamp('M')
    q=z.merge(x[['month','asset','am','pm','ccy_observed']],on=['month','asset'],how='left',validate='m:1')
    return q.merge(a[['asset','month','xlm']],on=['month','asset'],how='left',validate='m:1')
def create(m,x):
    bits=[]; audit=[]
    g=G/'private'
    f=pd.read_parquet(g/(m+'_features.parquet'),columns=['sid','date','asset','sd21','negative_estimate','spread_bps','adv21'])
    f.asset=f.asset.astype(str)
    gaps=pd.read_csv(g/('USA_gaps.csv' if m=='USA' else 'EU_gaps.csv'))
    gaps=gaps[['adv','sid','H','asset']].drop_duplicates().assign(alert=True)
    ref=pd.read_csv(G/'results/comparison.csv')
    for adv in LEVELS:
        path=g/str(adv)
        z=pd.read_parquet(path/(m+'_validation.parquet'))
        z.asset=z.asset.astype(str)
        assert not z.duplicated(I+['asset']).any() and z.adv21.ge(adv).all()
        assert np.isfinite(z[['mix_resid','mom63']]).all().all()
        if m=='USA':assert not z.asset.isin(['FFR','BTF','WBND','FRAK']).any()
        ranks=select(z.drop(columns=['fwd','used']))
        for k in ['mom','model']:assert ranks.groupby(I)[k].sum().eq(10).all()
        if adv==1000000:assert ranks.model.equals(ranks.restricted)
        ranks['adv']=adv
        ranks['market']=m
        ranks['fwd']=z.fwd
        ranks['used']=z.used
        z=ranks.merge(f,on=['asset','sid'],how='left',suffixes=['','_f'],validate='m:1')
        for k in ['adv21','spread_bps']:np.testing.assert_allclose(z[k],z[k+'_f'],equal_nan=True)
        assert z.sd21.gt(0).all()
        z=z.drop(columns=['adv21_f','spread_bps_f'])
        y=pd.read_parquet(path/(m+'_outcomes.parquet'))
        y.asset=y.asset.astype(str)
        z=z.merge(y[I+['asset','entry','exit','maturity','early','fwd','approved_for_model']],on=I+['asset'],validate='1:1',how='left',suffixes=['','_y'])
        np.testing.assert_allclose(z.fwd,z.fwd_y,equal_nan=True)
        assert (z.date<z.entry).all() and (z.exit<=z.maturity).all() and z.approved_for_model.eq(False).all()
        z=z.drop(columns=['fwd_y','approved_for_model'])
        z=z.merge(gaps,on=['adv','sid','H','asset'],validate='m:1',how='left')
        z['alert']=z.alert.eq(True)
        z['gross']=1.e4*z.fwd
        z['base']=z.groupby(I,sort=False).gross.transform('mean')
        z['breadth']=z.groupby(I,sort=False).gross.transform('size')
        z['observed']=z.groupby(I,sort=False).gross.transform('count')
        # Mean IC within each liquidity group; at least ten, 80% of group observed.
        for (v,h),q in z.groupby(['view','H']):
            r=ref[(ref.market==m)&(ref.adv==adv)&(ref['view']==v)&(ref.H==h)].iloc[0]
            assert q.sid.nunique()==r.sched and q.loc[q.used,'sid'].nunique()==r.n
            top=q[q.model]
            assert abs(top.spread_bps.notna().mean()-r.top10_coverage)<1.e-10
            for part,a in [('all',q),('below',q[~q.liquid]),('above',q[q.liquid])]:
                if not len(a):continue
                b=a[a.used&a.fwd.notna()]
                ranks=b.groupby('sid')[['mix_resid','fwd']].rank()
                ranks=ranks-ranks.groupby(b.sid).transform('mean')
                std=ranks.pow(2).groupby(b.sid).sum().pow(.5)
                ic=(ranks.mix_resid*ranks.fwd).groupby(b.sid).sum()/(std.mix_resid*std.fwd)
                n=b.groupby('sid').size()
                eligible=(n>=10)&(n>=.8*a.groupby('sid').size().reindex(n.index))
                ic=ic.fillna(0).loc[eligible]
                if part=='all':
                    assert abs(ic.mean()-r.rank_ic)<1.e-10 and len(ic)==r.n
                data=stats(ic)
                audit.append(dict(market=m,view=v,H=h,adv=adv,scope=part,dates=len(ic),rank_ic=ic.mean(),t=data.get('t'),median_count=n.median(),se=data.get('se')))
        bits.append(z.loc[z.model|z.restricted|z.mom].copy())
    z=pd.concat(bits,ignore_index=True)
    z=add_prices(z,x,m=='USA')
    if m!='USA':
        z=time_cost(z)
        for (v,h,adv),q in z[z.model].groupby(['view','H','adv']):
            r=ref[(ref.market==m)&(ref.adv==adv)&(ref['view']==v)&(ref.H==h)].iloc[0]
            assert abs(q.xlm.median()-r.top10_xlm_median_bp)<1e-8
    return z,audit
if __name__=='__main__':
    control()
    blocks=[]; checks=[]
    for us in (False,True):
        x=prices(us)
        for m in (['USA'] if us else ['TR','EU']):
            z,a=create(m,x)
            print(m,len(z),z.alert.sum(),flush=True)
            blocks.append(z);checks.extend(a)
        del x
    z=pd.concat(blocks,ignore_index=True)
    assert not z.duplicated(COLS+['sid','asset']).any()
    z.to_parquet(P/'tickets.parquet',index=False,compression='zstd')
    pd.DataFrame(checks).to_csv(R/'rank_ic.csv',index=False)
    z[z.alert].to_csv(P/'alerts.csv',index=False)
