"""Independent recount of the original 948 and matched-source tests. No weights."""
from raw import *
from src.features import roll
from src.gates import require
def retest():
    require()
    z=archive('Perseo_EQ17')
    axis=np.load(io.BytesIO(z.read('conto_TR/assi.npz')),allow_pickle=False)
    dates=pd.DatetimeIndex(axis['dates']);keys=pd.Index(axis['names'])
    raw=np.load(io.BytesIO(z.read('conto_TR/barre.npz')),allow_pickle=False)['raw']
    o,l,h,c,v,d,s,a=np.moveaxis(raw,2,0)
    valid=(l>0)&(l<=o)&(l<=c)&(h>=o)&(h>=c)&(v>0)&(a==1)&(d>=0)&(s>0)
    tr=pd.read_csv(z.open('controlli/rettifiche.csv'),parse_dates=['data','dopo'])
    tr=tr[(tr.area=='TR')&tr.data.between(DAY,END)&(tr.dopo>tr.data)]
    later=np.full(valid.shape,-1,dtype=np.int32)
    tx=dates.get_indexer(tr.data);ix=keys.get_indexer(tr.codice)
    assert min(tx)>=0 and min(ix)>=0
    later[tx,ix]=dates.searchsorted(tr.dopo)
    old=roll(np.where(valid,c*v,np.nan),21)
    wait=roll(later,21,'max')>np.arange(len(dates))[:,None]
    found=(old>=C['adv_min'])&wait
    i,j=np.where(found)
    assert len(i)==948 and len(set(i))==113 and len(set(j))==350
    new=np.load(P/'tr_check.npz',allow_pickle=False)
    nt=pd.DatetimeIndex(new['dates']).get_indexer(dates)
    nk=pd.Index(new['keys']).get_indexer(keys)
    assert (nt>=0).all() and (np.diff(nt)==1).all()
    # Full matched period, strict like-for-like positive volume, no 2019 advantage.
    elig=new['strict'][nt][:,nk.clip(0)]&(nk>=0)[None,:]
    check=new['adv'][nt][:,nk.clip(0)]
    check[:,nk<0]=np.nan
    orig=(old>=C['adv_min'])&(nk>=0)[None,:]
    c0=new['close'][nt][:,nk.clip(0)]
    v0=new['volume'][nt][:,nk.clip(0)]
    comparable=(nk[ix]>=0)&np.isfinite(c0[tx,ix])&(c0[tx,ix]>0)&(v0[tx,ix]>0)
    report=pd.DataFrame(dict(signal=dates[i],isin=keys[j],original_adv=old[i,j],
                   source_adv=check[i,j],matched=nk[j]>=0,source_pass=elig[i,j]))
    report['category']=np.select([~report.matched,report.source_pass,report.source_adv.isna(),
                report.source_adv<C['adv_min']],['missing_id','still_above','incomplete','below'],default='invalid_or_zero_volume')
    current_volume=v0[i,j]
    report['category_strict']=np.select([~report.matched,report.source_pass,report.source_adv.isna(),
                report.category.eq('invalid_or_zero_volume')|(report.source_adv.notna()&
                ~np.isfinite(roll(np.where(v0>0,v0,np.nan),21)[i,j]) )],
                ['missing_id','still_above','incomplete','zero_in_window'],default='below')
    report['category_with_zero']=np.select([~report.matched,report.source_adv.isna(),
                    report.source_adv<C['adv_min'],current_volume==0],
                    ['missing_id','incomplete','below','today_zero'],default='still_above')
    pd.crosstab(report.category_strict,report.category_with_zero).to_csv('results/TR_rules.csv')
    report.to_parquet(P/'TR_948.parquet',index=False)
    result=report.groupby([report.signal.dt.year,'category_strict']).size().unstack(fill_value=0)
    result.to_csv('results/TR_948.csv')
    stats=dict(rebuilt=len(i),ids=len(set(j)),days=len(set(i)),strict=report.category_strict.value_counts().to_dict(),with_zero=report.category_with_zero.value_counts().to_dict(),
        matched_symbols=int((nk>=0).sum()),old_only=int((orig[20:]&~elig[20:]).sum()),
        new_only=int((elig[20:]&~orig[20:]).sum()),both=int((elig[20:]&orig[20:]).sum()),
        repairs_with_usable_source_close_and_volume=int(comparable.sum()),
        repairs_with_disagreeing_close_over_1bp=int((comparable&(np.abs(c0[tx,ix]/c[tx,ix]-1)>.0001)).sum()))
    # Check direct means on every rebuildable alerted window, not just threshold signs.
    t=nt[i][:,None]-np.arange(21)
    k=nk[j][:,None].clip(0)
    winv=new['volume'][t,k];winc=new['close'][t,k]
    yes=report.source_adv.notna().values
    np.testing.assert_allclose((winv*winc).mean(1)[yes],report.source_adv[yes],rtol=1e-10)
    (P.parent/'results/TR_948.json').write_text(json.dumps(stats,indent=2)+'\n')
    print(stats)
def vintage():
    meta=pd.read_parquet(P/'chart_meta.parquet')
    prices=pd.read_parquet(P/'chart_prices.parquet')
    y=meta[meta.src=='W18_EU'].merge(meta[meta.src=='OLC'],on=['key','symbol'],validate='1:1')
    cols=['date','key','symbol']+FIELDS+['dist','split','adj']
    def fetch(ind):
        d=y[['key','symbol','rid_'+ind]].rename(columns={'rid_'+ind:'rid'})
        return d.merge(prices,on='rid',validate='1:m')[cols]
    joined=fetch('x').merge(fetch('y'),on=['key','symbol','date'],how='outer',indicator=True,validate='1:1')
    joined=joined[joined.date.between(DAY,END)]
    both=(joined.close_x>0)&(joined.close_y>0)
    stats=dict(symbols=len(y),pairs=int(both.sum()),close_divergent_1bp=int((both&(abs(joined.close_x/joined.close_y-1)>.0001)).sum()),
        open_divergent_1bp=int((both&(abs(joined.open_x/joined.open_y-1)>.0001)).sum()),
        only_one_close=int(((joined.close_x>0)^(joined.close_y>0)).sum()),
        unmatched_dividends=int((both&(abs(joined.dist_x-joined.dist_y)>.000001)).sum()),
        volume_diff=int((both&(joined.volume_x!=joined.volume_y)).sum()))
    (P.parent/'results/vintages.json').write_text(json.dumps(stats,indent=2)+'\n')
    print(stats)
if __name__=='__main__':
    retest()
    vintage()
