from common import *
def prior():
    e=pd.read_parquet(Q/'US_events.parquet')
    s=e[e.key.isin(series())&e.date.between(DAY,END)&e.ratio.notna()][['key','date','ratio']].copy()
    r=pl.scan_parquet(Q/'USA_research.parquet').filter(pl.col('split_reported').is_not_null()).select(
          pl.col('ticker').alias('key'),'date','matching_etf','split_plausible_raw_pair','screen_research','liquid_research').collect().to_pandas()
    s=s.merge(r,how='left',validate='1:1')
    s['in_01C']=True
    s['open_01C']=~s.split_plausible_raw_pair.eq(True)
    assert len(s)==472 and s.open_01C.sum()==128
    return s
def events():
    s=prior()
    n=pd.DataFrame(sql('check_split')).rename(columns={'act_symbol':'key','ex_date':'date'})
    n=n[n.key.isin(series())].copy()
    n.date=pd.to_datetime(n.date)
    n['ratio_new']=n.to_factor.astype(float)/n.for_factor.astype(float)
    a=s.merge(n[['key','date','ratio_new']],how='outer',on=['key','date'],validate='1:1')
    assert (a.ratio-a.ratio_new).abs().dropna().lt(1e-8).all()
    a['ratio']=a.ratio.combine_first(a.ratio_new)
    a['source']=np.select([a.open_01C.eq(True),a.in_01C.eq(True)],['01C_pending','01C_plausible'],default='new')
    return a
def resolve(a,n):
    # Map to the closest documented action for that instrument within 35 calendar days.
    a=a.reset_index(drop=True).reset_index(names='id')
    assert not n.duplicated(['key','effective']).any()
    b=a.merge(n,on='key',how='left')
    b['diff']=(b.date-b.effective).dt.days.abs()
    b.loc[b.kind.eq('reused_non_etf'),'diff']=0
    b=b[b['diff'].le(35)].sort_values(['id','diff'])
    assert not b.duplicated(['id','diff']).any()
    b=b.drop_duplicates('id')
    z=a.merge(b[['id','effective','kind','numerator','denominator','document']],on='id',how='left',validate='1:1')
    z['confirmed_factor']=z.numerator/z.denominator
    ratio_ok=(z.confirmed_factor-z.ratio).abs().lt(1e-7)
    z['status']=np.select([z.kind.eq('reused_non_etf'),z.kind.eq('ETN'),
        z.effective.notna()&~ratio_ok,z.effective.eq(z.date)&ratio_ok,z.effective.notna()&ratio_ok],
        ['different_instrument','not_ETF','ratio_conflict','confirmed','wrong_date'],default='price_only')
    z['event_key']=z.key.where(z.kind.eq('notice'))
    z['deduplicated']=z.status.isin(['confirmed','wrong_date']) & z.duplicated(['event_key','effective'],keep=False)
    return z.drop(columns='event_key')
def fetch_bars(keys):
    base=primary_price(keys,['open','close','volume'])
    base['provider']='01C_market_archive'
    frames=[]
    for pat in ['oldpairs_*','second_23','pairs_*','newpair_*','isolated_*','exit_*']:
        for f in sorted(W.glob(pat)):
            items=sql(f.name)
            if items:frames.append(pd.DataFrame(items).assign(provider=f.name))
    rec=pd.concat(frames,ignore_index=True).rename(columns={'act_symbol':'key'})
    rec.date=pd.to_datetime(rec.date)
    rec=rec[['date','key','open','close','volume','provider']].astype({'open':float,'close':float,'volume':float})
    assert not rec.drop(columns='provider').drop_duplicates().duplicated(['date','key']).any()
    return base,rec.drop_duplicates(['key','date'])
def test_scale(a,base,rec):
    t=a[['key','effective','confirmed_factor']].drop_duplicates().dropna().copy()
    cal=days('USA')
    i=cal.get_indexer(t.effective)
    assert (i>0).all()
    t['prev']=cal[i-1]
    t['after_key']=t.key.replace({'NUSI':'QQQH'})
    t['before_key']=t.key.replace({'NZAC':'LOWC'})
    p=pl.scan_parquet(Q/'USA_research.parquet').select(pl.col('ticker').alias('key'),'date','open','close','volume','source_code').filter(pl.col('key').is_in(sorted(set(t.key)|{'LOWC','QQQH'}))&(pl.col('source_code')==0)).collect().to_pandas()
    for label,px in [('archive',base),('download',rec),('original',p)]:
        valid=px[px.volume.gt(0)&px.close.gt(0)&px.open.gt(0)]
        first=valid[['date','key','close']].rename(columns={'key':'before_key','date':'prev','close':'prev_'+label})
        last=valid[['date','key','open']].rename(columns={'key':'after_key','date':'effective','open':'open_'+label})
        t=t.merge(first,how='left',validate='m:1').merge(last,how='left',validate='m:1')
        r=t['open_'+label]/t['prev_'+label]
        t['jump_'+label]=r-1
        t['after_factor_'+label]=r*t.confirmed_factor-1
        # Diagnostic only. A 20% shock may be real. Never use the size of the return to choose a price.
        t['basis_'+label]=np.select([r.isna(),(t['after_factor_'+label].abs()<=.20)&((r-1).abs()>.20),
              ((r-1).abs()<=.20)&(t['after_factor_'+label].abs()>.20)],
            ['missing','raw_compatible','smooth_compatible'],default='uncertain')
    t['usable_at_t']=False
    return t
def run():
    setup()
    a=events()
    n=pd.read_csv('notices.csv',parse_dates=['effective'])
    z=resolve(a,n)
    need=z[z.source.ne('01C_plausible')]
    print(need[need.status.isin(['ratio_conflict','price_only'])][['key','date','ratio']].head())
    prices=fetch_bars(set(n.key)|{'QQQH','LOWC'})
    paired=test_scale(z[z.kind.eq('notice')],*prices)
    status=paired[['basis_archive','basis_download','basis_original']]
    paired['n_raw']=status.eq('raw_compatible').sum(axis=1)
    paired['n_smooth']=status.eq('smooth_compatible').sum(axis=1)
    paired['n_pairs']=status.ne('missing').sum(axis=1)
    paired['scale_unresolved']=paired.n_pairs.eq(0)|((paired.n_raw==0)&(paired.n_smooth==0))|((paired.n_raw>0)&(paired.n_smooth>0))
    paired.to_csv(P/'split_prices.csv',index=False)
    z['apply_to_nominal_automatically']=False
    z.to_csv(P/'USA_splits.csv',index=False)
    pd.crosstab(z.source,z.status).to_csv(R/'splits_by_type.csv')
    old=z[z.source.eq('01C_pending')]
    js('splits',dict(old=len(old),missing_row=old.split_plausible_raw_pair.isna().sum(),
       original=old.status.value_counts().to_dict(),additional=len(z[z.source.eq('new')]),
       new=z[z.source.eq('new')].status.value_counts().to_dict(),all=z.status.value_counts().to_dict(),
       documents=n.document.nunique(),unique_ETF_actions=len(paired),confirmed_extra_dates=z[z.source.eq('01C_plausible')&z.status.eq('wrong_date')].shape[0],
       archive=paired.basis_archive.value_counts().to_dict(),latest=paired.basis_download.value_counts().to_dict(),
       no_prices=paired.n_pairs.eq(0).sum(),no_external=(paired.basis_archive.eq('missing')&paired.basis_download.eq('missing')).sum(),uncertain=paired.scale_unresolved.sum(),by_original=paired.basis_original.value_counts().to_dict(),
       incompatible=((paired.basis_archive.eq('raw_compatible')&paired.basis_download.eq('smooth_compatible'))|
                     (paired.basis_archive.eq('smooth_compatible')&paired.basis_download.eq('raw_compatible'))).sum()))
if __name__=='__main__':run()
