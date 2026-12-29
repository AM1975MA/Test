"""Check inherited panels and compare provider definitions. No substitution into the panels."""
from collect import *
from zipfile import ZipFile
from os import environ

def verify_inputs():
    root=Path(environ.get('ARCHIVE_DIR','/mnt/data'))
    rows=[]
    source=D.parent/'results/inputs.csv'
    with ZipFile(root/'Alfy_01D.zip') as archive:
        assert archive.read('results/inputs.csv')==source.read_bytes()
    prior=pd.read_csv(source).set_index('path').sha256.to_dict()
    for v,base,files in [('D',D,'USA_research_D.parquet XETRA_research_D.parquet USA_899.csv USA_exit_priority.csv EU_77.csv split_prices.csv USA_log.csv ../results/europe.json ../results/gate01D.json'),
                        ('C',Q,'USA_research.parquet XETA_exits.parquet db.parquet us_pricing.parquet'),
                        ('B',B,'sec_reports.parquet xeta.parquet')]:
        with ZipFile(root/('Alfy_01'+v+'.zip')) as z:
            hashes={s[66:]:s[:64] for s in z.read('SHA256.txt').decode().splitlines()}
        for name in files.split():
            f=base/name
            rel=f.resolve().relative_to(base.parent.resolve()).as_posix()
            dig=check_hash(f)
            matches=[k for k in hashes if k==rel or k.endswith('/'+rel)]
            if matches:assert len(matches)==1 and hashes[matches[0]]==dig
            if v=='D':assert matches
            if str(f) in prior:assert prior[str(f)]==dig
            assert matches or str(f) in prior
            rows.append((v,rel,f.stat().st_size,dig,bool(matches),str(f) in prior))
    pd.DataFrame(rows,columns=['stage','name','bytes','sha256','prior_manifest','earlier_inventory']).to_csv(P/'inputs.csv',index=False)
    return sum(a[-2] for a in rows)

def coverage(m):
    us=m=='USA'
    g=pl.scan_parquet(D/(('USA' if us else 'XETRA')+'_research_D.parquet')).filter(pl.col('date').is_between(DAY,END))
    if m=='TR':g=g.filter(pl.col('tr'))
    asset='ticker' if us else 'isin'
    c=pl.col
    ok=c('liquid_research' if us else 'ready')
    sensitive=c('liquid_sensitivity_D' if us else 'ready_sensitivity')
    gap=c('cash_conflict') if us else (c('dist').is_null()|c('split').is_null()|c('dist').is_nan()|c('split').is_nan())
    risk=c('split_in_253') if us else (c('split_window')|c('event_gap'))
    dry=(c('adv21')<1e6)|~c('adv21').is_finite()|(c('volume')<=0)
    out=g.select(rows=pl.len(),assets=c(asset).n_unique(),start=c('date').min().dt.date().cast(pl.String),
        end=c('date').max().dt.date().cast(pl.String),research=ok.sum(),sensitive=sensitive.sum(),
        unknown_or_conflict=gap.sum(),gap_above_threshold=(gap&~dry.fill_null(True)).sum(),exposed=(ok&gap).sum(),risk_remains=(sensitive&risk).sum(),
        below_or_invalid=(ok&dry.fill_null(True)).sum(),approved=c('approved_for_model').fill_null(True).sum(),
        unclassified=ok.is_null().sum()).collect().row(0,named=True)
    if not us:
        old=json.loads((D.parent/'results/europe.json').read_text())[m]
        assert out['rows']==old['rows'] and out['unknown_or_conflict']==old['unknown']
        out['potential_distribution_D']=old['candidate_distribution_unknown']
    return out

def compare():
    # Exploratory: compare original D and external PNP, not two vintages of the same file.
    a=pl.scan_parquet(D/'USA_research_D.parquet').filter(pl.col('source_code')==0).select('ticker','date','close','volume','adv21','screen_research','liquid_research','split_in_21')
    u=pl.scan_parquet(Q/'us_pricing.parquet').select(ticker='key',date='date',c='close',v='volume')
    cal=days('USA')
    i=pl.from_pandas(pd.DataFrame(dict(date=cal,sid=np.arange(len(cal))))).lazy()
    dt=a.collect_schema()['date']
    g=a.join(u.with_columns(pl.col('date').cast(dt)),on=['ticker','date'],validate='1:1').join(i.with_columns(pl.col('date').cast(dt)),on='date',validate='m:1')
    c=pl.col
    g=g.filter((c('volume')>0)&(c('v')>0)&(c('c')>0)&((c('close')/c('c')-1).abs()<=.002)).sort(['ticker','date'])
    g=g.with_columns(start_sid=c('sid').shift(20).over('ticker'),panel=(c('close')*c('volume')).rolling_mean(21).over('ticker'),
         external=(c('c')*c('v')).rolling_mean(21).over('ticker'),volume_only=(c('close')*c('v')).rolling_mean(21).over('ticker'))
    g=g.filter((c('sid')-c('start_sid')==20)&c('date').is_between(DAY,END)&c('screen_research')&~c('split_in_21')&c('adv21').is_finite())
    cols=['date','ticker','panel','external','volume_only','adv21','liquid_research']
    q=g.select(*cols).collect()
    assert q.height and q.select(((c('panel')-c('adv21')).abs()/c('adv21')).max()).item()<1e-7
    q=q.with_columns(add=(~c('liquid_research')&(c('external')>=1e6)),remove=c('liquid_research')&(c('external')<1e6),
                     volume_flip=c('liquid_research')!=(c('volume_only')>=1e6))
    v=q.filter(c('add')|c('remove'))
    v.with_columns(pl.lit(False).alias('approved_for_model')).write_parquet(P/'provider_switches.parquet')
    q.group_by(c('date').dt.year().alias('year')).agg(n=pl.len(),symbols=c('ticker').n_unique(),
        add=c('add').sum(),remove=c('remove').sum(),volume_flip=c('volume_flip').sum()).sort('year').write_csv(R/'provider.csv')
    return dict(pairs=q.height,assets=q['ticker'].n_unique(),windows=v.height,
         switched_assets=v['ticker'].n_unique(),add=v['add'].sum(),remove=v['remove'].sum(),same_direction=v['volume_flip'].sum())

if __name__=='__main__':
    setup()
    n=verify_inputs()
    checks=json.loads((D.parent/'results/gate01D.json').read_text())['checks']
    js('coverage',dict(prior_matched=n,panels={m:coverage(m) for m in ['TR','USA','EU']},inherited=checks))
    js('provider',compare())
