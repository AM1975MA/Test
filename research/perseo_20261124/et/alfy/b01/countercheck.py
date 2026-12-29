"""Separate retrospective FT check, with no transfer of quotes or eligibility."""
from raw import *
from src.features import roll
def run():
    require()
    z=archive('Perseo_EQ17')
    keys=pd.read_parquet(P/'TR_series.parquet').index
    meta=pd.read_parquet(P/'chart_meta.parquet')
    meta=meta.loc[meta.src.eq('OLC')&meta.key.isin(keys)]
    assert meta.symbol.is_unique and meta.key.is_unique
    rows=[]
    for r in meta.itertuples():
        if not r.symbol.endswith('.DE'):continue
        code=r.symbol[:-3]
        f='cache/ft/'+code
        if f+'.txt' not in z.NameToInfo or f+'_full.csv.gz' not in z.NameToInfo:continue
        title=z.read(f+'.txt').decode(errors='replace')
        if code+':GER:EUR' not in title:continue
        a=pd.read_csv(z.open(f+'_full.csv.gz'),compression='gzip')
        a=a[~a.duplicated('date',keep=False)&a.date.between(START,END)].copy()
        a['key']=r.key
        rows.append(a)
    x=pd.concat(rows,ignore_index=True)
    x.date=pd.to_datetime(x.date)
    cal=sessions('XETR')
    x=x.loc[x.date.isin(cal)]
    ok=(x.l>0)&(x.l<=x.o)&(x.l<=x.c)&(x.h>=x.o)&(x.h>=x.c)&(x.v>=0)&(x.v==np.floor(x.v))
    def matrix(v):
        return v.unstack().reindex(index=cal,columns=keys).to_numpy()
    a=x.loc[ok].set_index(['date','key'],verify_integrity=True)
    v=matrix(a.v)
    c=matrix(a.c)
    adv=roll(v*c,21)
    n=np.load(P/'tr_check.npz')
    assert np.array_equal(n['keys'],keys) and np.array_equal(n['dates'],cal)
    right=n['volume']
    covered=(v>0)&(right==0)&(n['close']>0)
    old=pd.read_parquet(P/'TR_948.parquet')
    i=cal.get_indexer(old.signal)
    j=keys.get_indexer(old['isin'])
    assert min(i)>=0
    q=old[['signal','isin','category_with_zero']].copy()
    q['adv_ft']=np.where(j<0,np.nan,adv[i,j.clip(0)])
    q['volume_ft']=np.where(j<0,np.nan,v[i,j.clip(0)])
    q['other_volume']=np.where(j<0,np.nan,right[i,j.clip(0)])
    q['ft_diagnostic']=np.select([q.adv_ft.isna(),q.adv_ft<C['adv_min'],q.volume_ft==0],
                                ['incomplete','below','today_zero'],default='above')
    q.to_parquet(P/'ft_948.parquet',index=False)
    cross=pd.crosstab(q.category_with_zero,q.ft_diagnostic)
    cross.to_csv('results/FT_948.csv')
    t=pd.DataFrame(dict(positive_ft=(v>0).sum(1),zero_other_positive_ft=covered.sum(1),
                   adv21_ft=((v>0)&(adv>=C['adv_min'])).sum(1)),index=cal).loc[DAY:]
    t.index.name='date'
    t.to_csv('results/FT_days.csv')
    data=dict(tickers_matched=int(x.key.nunique()),ticker_date_disagreement=int(t.zero_other_positive_ft.sum()),
         above_ft=int(q.ft_diagnostic.eq('above').sum()),positive_ft_on_today_zero=int(
         (q.category_with_zero.eq('today_zero')&(q.volume_ft>0)).sum()),
         above_both_post=int(((q.signal>='2021-12-16')&q.category_with_zero.eq('still_above')&q.ft_diagnostic.eq('above')).sum()))
    print(data,cross,t.loc['2023-12-01':'2023-12-07'],sep='\n')
    Path('results/FT.json').write_text(json.dumps(data,indent=2)+'\n')
if __name__=='__main__':run()
