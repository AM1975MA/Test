"""US panel. Single-date changes only, isolated from the inherited W18 adjustment basis."""
from repair_eu import F,build,good,lag
from ingest import *
from us_direct import direct,calibrate
from asof import reg_us
from src.data import C
from src.features import roll
import pyarrow.parquet as pq,pyarrow as pa
def prices():
    g=pd.read_parquet(B/'USA_series.parquet')
    y=pd.read_parquet(B/'chart_meta.parquet')
    y=y.loc[y.src=='W18_USA',['key','rid','src']]
    aux=pd.read_parquet(B/'chart_prices.parquet',filters=[('rid','in',y.rid.tolist())]).merge(y,on='rid')
    a=pd.read_parquet(B/'us_sources.parquet')
    a=a[~a.dup].rename(columns={'symbol':'key'})
    original=pd.concat([a,aux],ignore_index=True)
    original=original[original.src.eq(original.key.map(g.source))]
    net=pl.scan_parquet(P/'us_pricing.parquet').filter(pl.col('key').is_in(g.index.tolist())).collect().to_pandas()
    net.date=pd.to_datetime(net.date)
    s=pd.read_parquet(P/'us500.parquet').rename(columns={'symbol':'key'})
    s.date=pd.to_datetime(s.date)
    return g,original,net,s
def events():
    u=pd.read_csv(W/'divfile',parse_dates=['ex_date']).rename(columns={'act_symbol':'key','ex_date':'date'})
    u=u[u.date.between(START,END)]
    rec=pd.read_parquet(P/'issuer.parquet')
    # Do not silently use API responses truncated at 1000 rows as evidence of absence.
    sets=[]
    for f in [*sorted(W.glob('annual_?')),*sorted(W.glob('splits_?'))]:
        r=json.loads(f.read_text())
        if r['query_execution_status']!='Success':continue
        sets.append(pd.DataFrame(r['rows']))
    sc=pd.read_csv(W/'splitfile',parse_dates=['ex_date'])
    for s in sets:
        if s.empty:continue
        s.ex_date=pd.to_datetime(s.ex_date)
        if 'amount' in s:
            tmp=s[s.ex_date>'2026-01-23']
            u=pd.concat([u,tmp.rename(columns={'act_symbol':'key','ex_date':'date'})],ignore_index=True)
        else:
            ss=s[s.ex_date>'2026-01-23']
            if 'for_factor' in ss:sc=pd.concat([sc,ss],ignore_index=True)
    sc=sc[sc.ex_date.between(START,END)].rename(columns={'act_symbol':'key','ex_date':'date'})
    sc['ratio']=sc.to_factor.astype(float)/sc.for_factor.astype(float)
    u.amount=u.amount.astype(float)
    u=u[u.amount.gt(0)&~u.duplicated(['key','date'],keep=False)]
    sc=sc[sc.ratio.gt(0)&~sc.duplicated(['key','date'],keep=False)]
    rec=rec[~rec.duplicate]
    events=rec.merge(u,on=['key','date'],how='outer',suffixes=('_issuer','_vendor'),validate='1:1')
    both=events.amount_issuer.notna()&events.amount_vendor.notna()
    events['conflict']=both&((events.amount_issuer-events.amount_vendor).abs()>.001)
    events['cash']=events.amount_issuer.combine_first(events.amount_vendor).where(~events.conflict)
    events['source']=events.source.fillna('market_archive')
    events=events.merge(sc[['key','date','ratio']],on=['key','date'],how='outer',validate='1:1')
    events.to_parquet(P/'US_events.parquet',index=False)
    return events
def modify(primary,net,add,reg,split):
    v=good(primary)&(primary[4]>0)
    n=good(net)&(net[4]>0)
    a=good(add)&(add[4]>0)
    with np.errstate(divide='ignore',invalid='ignore'):
        agree=v&n&(np.abs(primary[3]/net[3]-1)<.002)
        alt=v&a&(np.abs(primary[3]/add[3]-1)<.002)
        match=n&a&(np.abs(net[3]/add[3]-1)<.002)
        past=pd.DataFrame(np.where(v,primary[3],np.nan)).shift().ffill(limit=6).to_numpy()
        # Establish price scale before the first missing observation.
        def past_match(ok,paired):
            count=lag(ok.astype(int))
            ncon=np.nancumsum(count,axis=0)
            last=pd.DataFrame(np.where(paired,ok.astype(float),np.nan)).shift().ffill().to_numpy()
            return (ncon>=5)&(last==1)
        aligned=past_match(agree,v&n)
        alt_valid=past_match(alt,v&a)
        # Exclude cases with an unresolved scale change at the handoff.
        netstep=np.where(np.isfinite(past),net[3]/past,net[3]/lag(net[3]))
        baseok=np.isfinite(netstep)&(np.abs(netstep-1)<.23)
        added=(np.abs(add[3]/past-1)<.23)
        code=np.zeros(v.shape,dtype=np.int8)
        allowed=~v&reg&~np.isfinite(split)
        code[allowed&a&alt_valid&added&~n]=2
        code[allowed&n&baseok&aligned&(~a|match)]=1
        code[(code>0)&match]=3
    return [np.select([code==2,code>0],[e,f],default=p) for p,f,e in zip(primary,net,add)],code
def run():
    require()
    assert C['adv_min']==1e6
    g,original,net,extra=prices()
    online=direct()
    actions=events()
    sx=pd.read_csv(W/'symfile')
    tag=sx[sx.is_etf.eq(1)&sx.is_test_issue.eq(0)]
    h=pd.read_parquet(B/'sec_reports.parquet');end=pd.read_parquet(B/'sec_terminations.parquet')
    cal=sessions('XNYS')
    use=cal>=DAY
    counts=[];details=[];writer=None
    for start in range(0,len(g),275):
        keys=g.index[start:start+275]
        ori,ext,other=[list(build(x[x.key.isin(keys)],cal,keys,F)) for x in [original,net,extra]]
        a=actions[actions.key.isin(keys)].copy()
        a['error']=a.conflict.eq(True).astype(float)
        div,sp,err=build(a,cal,keys,['cash','ratio','error'])
        reg=reg_us(cal,keys,h,end)
        # New rows are allowed only on tickers identified as ETFs by the security master as well.
        eligible=reg&keys.isin(tag.act_symbol)[None,:]
        new,code=modify(ori,ext,other,eligible,sp)
        for day in ['2021-11-30','2024-01-23','2025-11-20']:
            j=cal.searchsorted(day,side='right')
            shortened=[[v[:j] for v in group] for group in [ori,ext,other]]
            _,cmp=modify(*shortened,eligible[:j],sp[:j])
            np.testing.assert_array_equal(code[:j],cmp)
        live=list(build(online[online.key.isin(keys)],cal,keys,F))
        recovered,previous_match=calibrate(ori,live,good,lag)
        recovered &= (~np.isfinite(sp))&(code==0)
        code[recovered]=4
        code[recovered&previous_match]=5
        new=[np.where(recovered,r,y) for r,y in zip(live,new)]
        valid=good(new)
        active=valid&(new[4]>0)
        adv=roll(np.where(valid,new[3]*new[4],np.nan),21)
        filled=code>0
        exists=ori[3]>0
        inside=(~exists)&np.maximum.accumulate(exists,axis=0)&np.maximum.accumulate(exists[::-1],axis=0)[::-1]
        earlier=np.maximum.accumulate(exists,axis=0)
        external=good(ext)&(ext[4]>0)
        with np.errstate(divide='ignore',invalid='ignore'):
            # Split check is on unadjusted pairs in this source only. No cross-source return.
            ratio=ext[3]/lag(ext[3])
            valid_split=np.isfinite(sp)&external&(lag(external)==1)&(abs(ratio*sp-1)<.20)&(abs(ratio-1)>.25)
        before=good(ori)&(ori[4]>0)
        signals=dict(online_bar=(code>=4),online_paired=code==5,online_eligible=(code>=4)&eligible,unfiltered=filled&~eligible,prior=before,recovered=filled,valid=active,external_valid=external,
             extension=filled&~inside&~exists&earlier,inside=inside,inside_left=inside&~filled,
             zero_or_bad=filled&exists,matched_two=code==3,eligible_research=eligible&active,
             liquid=active&(adv>=C['adv_min']),paid=np.isfinite(div)&active,split_verified=valid_split,
             split_unverified=np.isfinite(sp)&~valid_split,cash_conflict=err==1)
        assert np.array_equal(before|filled,active)
        counts.append(pd.DataFrame({k:v[use].sum(1) for k,v in signals.items()},index=cal[use]))
        details.append(pd.DataFrame({k:v[use].sum(0) for k,v in signals.items()},index=keys))
        i,j=np.where(eligible|active|exists|external)
        rec=dict(date=cal[i],ticker=keys[j],source_code=code[i,j],regulatory_match=reg[i,j],
          matching_etf=eligible[i,j],cash_observed=div[i,j],split_reported=sp[i,j],
          cash_conflict=(err==1)[i,j],split_plausible_raw_pair=valid_split[i,j],adv21=adv[i,j])
        for f,o,n in zip(F,ori,new):
            rec[f]=n[i,j]
            rec['orig_'+f]=np.where(filled[i,j],o[i,j],np.nan)
        tb=pa.Table.from_pandas(pd.DataFrame(rec),preserve_index=False)
        if writer is None:writer=pq.ParquetWriter(P/'USA.parquet',tb.schema,compression='zstd')
        writer.write_table(tb)
        print(start,filled.sum(),flush=True)
    writer.close()
    daily=sum(counts)
    daily.index.name='date'
    prev=pd.read_csv('../b01/results/USA_daily.csv',parse_dates=['date']).set_index('date')
    assert daily.prior.equals(prev.observed)
    daily['prior_liquid']=prev.liquid
    daily.to_csv(R/'USA_days.csv')
    daily.groupby(daily.index.year).median().to_csv(R/'USA_years.csv')
    series=pd.concat(details)
    series['source']=g.source
    series.to_csv(P/'USA_series.csv')
    core=actions[actions.date.ge(DAY)&actions.key.isin(g.index)]
    sample=core[core.amount_issuer.notna()&core.amount_vendor.notna()]
    daily.loc[daily.inside.gt(0),['inside','inside_left','online_bar','online_paired','online_eligible']].to_csv(R/'USA_gaps.csv')
    st={k:int(daily[k].sum()) for k in daily.columns}
    st.update(series=int(len(series)),affected=int(series.recovered.gt(0).sum()),
              external_series=int(series.external_valid.gt(0).sum()),series_with_distributions=int(series.paid.gt(0).sum()),
              prior_median=float(prev.liquid.median()),new_median=float(daily.liquid.median()),
              issuer_paid=int(core.amount_issuer.notna().sum()),vendor_paid=int(core.amount_vendor.notna().sum()),
              matched_distributions=len(sample),different_gt_001=int(sample.conflict.eq(True).sum()))
    print(st)
    (R/'USA.json').write_text(json.dumps(st,indent=2)+'\n')
if __name__=='__main__':run()
