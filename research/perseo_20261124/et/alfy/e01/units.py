from collect import *
def observations():
    rows=[]
    for f in [*(W.glob('short_*')),*(W.glob('retry_*'))]:
        r=sql(f.name)
        if r:rows.append(pd.DataFrame(r).assign(snap=f.name))
    a=pd.concat(rows).rename(columns={'act_symbol':'key'})
    a.date=pd.to_datetime(a.date)
    fs=['open','high','low','close','volume']
    a=a.astype(dict.fromkeys(fs,float))
    assert not a.drop(columns='snap').drop_duplicates().duplicated(['key','date']).any()
    return a.sort_values('snap').drop_duplicates(['key','date'])
def match():
    events=pd.read_csv(D/'split_prices.csv',parse_dates=['effective']).query('scale_unresolved').reset_index(drop=True)
    cal=days('USA')
    i=cal.get_indexer(events.effective)
    assert min(i)>=3
    d=events.loc[events.index.repeat(6),['key','effective','before_key','after_key','confirmed_factor']].reset_index(names='id')
    d['lag']=np.tile(np.arange(-3,3),len(events))
    d['date']=cal[np.repeat(i,6)+d.lag]
    d['name']=d.after_key.where(d.lag.ge(0),d.before_key)
    d['post']=d.lag.ge(0)
    # A later symbol can have a restated past. Use it only to check equivalence of units.
    d['reference_name']=d.after_key
    src=pl.scan_parquet(Q/'USA_research.parquet').filter(pl.col('ticker').is_in(sorted(set(d.reference_name)|set(d.name)))).select(
        'ticker','date','source_code','open','high','low','close','volume','liquid_research','screen_research').collect().to_pandas()
    orig=src[src.source_code.eq(0)].rename(columns={'ticker':'reference_name'})
    raw=observations().rename(columns={'key':'name'})
    d=d.merge(orig,on=['reference_name','date'],how='left',validate='m:1').merge(raw,on=['name','date'],how='left',validate='m:1',suffixes=['','_raw'])
    d['valid']=True
    for s in ('','_raw'):
        o,h,l,c,v=[d[k+s] for k in ('open','high','low','close','volume')]
        d['valid']&=o.gt(0)&l.gt(0)&l.le(np.minimum(o,c))&h.ge(np.maximum(o,c))&v.gt(0)
    d['price_ratio']=(d.close_raw/d.close).where(d.valid)
    d['quantity_ratio']=(d.volume/d.volume_raw).where(d.valid)
    d['value_ratio']=(d.close_raw*d.volume_raw/(d.close*d.volume)).where(d.valid)
    d['unit_factor']=d.confirmed_factor.where(~d.post,1.)
    # Relative scale can be checked even when an additional split has happened later.
    k=d.groupby(['id','post'])[['price_ratio','quantity_ratio','value_ratio']].median().unstack()
    e=events[['key','effective','confirmed_factor','prev','after_key','before_key']].copy()
    e['pre']=d[~d.post].groupby('id').valid.sum()
    e['post']=d[d.post].groupby('id').valid.sum()
    for col,name in [('price_ratio','price'),('quantity_ratio','volume')]:
        e[name+'_implied']=k[(col,False)]/k[(col,True)]
        e[name+'_relative_error']=e[name+'_implied']/e.confirmed_factor-1
    e['max_turnover_error']=d.value_ratio.sub(1).abs().groupby(d.id).max()
    e['enough']=(e.pre>=2)&(e.post>=2)
    e['close_aligned']=e.enough&e.price_relative_error.abs().le(.002)
    e['volume_aligned']=e.enough&e.volume_relative_error.abs().le(.01)
    e['audit_pass']=e.close_aligned&e.volume_aligned&e.max_turnover_error.le(.02)
    e['raw_first_day']=d[d.lag.eq(0)].set_index('id').valid
    e['paired_nominal']=e.audit_pass&e.raw_first_day&d[d.lag.eq(-1)].set_index('id').valid
    e['event_day_liquid']=d[d.lag.eq(0)].set_index('id').liquid_research.eq(True)
    e['audit_only']=True
    e.to_csv(P/'split_units.csv',index=False)
    d['matched_event']=d.id.map(e.audit_pass)
    d['pair_observed']=d.id.map(e.paired_nominal)
    d['approved_for_model']=False
    d.to_parquet(P/'unit_observations.parquet',index=False)
    d.loc[d.valid&d.matched_event&d.pair_observed,['name','date','key','effective','lag','open_raw','high_raw','low_raw','close_raw','volume_raw','snap','approved_for_model']].to_parquet(P/'nominal_observations.parquet',index=False)
    js('units',dict(total=len(e),enough=e.enough.sum(),both=e.audit_pass.sum(),paired=e.paired_nominal.sum(),close=e.close_aligned.sum(),quantities=e.volume_aligned.sum(),
        diagnostic_pairs=(d.matched_event&d.valid).sum(),nominal_observations=(d.pair_observed&d.valid).sum(),pending=(~e.paired_nominal).sum(),event_day_liquid=e.event_day_liquid.sum(),unresolved_liquid=(e.event_day_liquid&~e.paired_nominal).sum(),model=0))
if __name__=='__main__':setup();match()
