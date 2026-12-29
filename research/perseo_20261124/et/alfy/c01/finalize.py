from ingest import *
from us_direct import direct
from repair_eu import F
def inspect():
    require()
    panel={}
    for m in ['XETRA','USA']:
        gaps=pd.read_parquet(P/(m+'_gaps.parquet'))
        src=P/('us_pricing.parquet' if m=='USA' else 'ft.parquet')
        cand=pl.scan_parquet(src).with_columns(pl.col('date').cast(pl.Datetime('ns'))).join(
                pl.from_pandas(gaps).lazy(),on=['key','date'],how='semi').collect().to_pandas()
        if m=='USA':cand=pd.concat([cand,direct()],ignore_index=True)
        v=gaps.merge(cand,on=['key','date'],how='left',validate='1:1')
        v['candidate_only']=v.close.notna()
        v['bar_valid']=v.low.gt(0)&v.low.le(np.minimum(v.open,v.close))&v.high.ge(np.maximum(v.close,v.open))&v.volume.gt(0)
        v['source']='FT' if m=='XETRA' else 'US market archive'
        if m=='XETRA':v['tr']=v.key.isin(pd.read_parquet(B/'TR_series.parquet').index)
        v.to_parquet(P/(m+'_unresolved.parquet'),index=False)
        panel[m]=v.groupby('scope').agg(gaps=('key','size'),price_candidate=('candidate_only','sum'),
                           valid_geometry_only=('bar_valid','sum')).to_dict('index')
        if m=='USA':v[v.scope.eq('previous')].to_csv(P/'USA_unresolved_31.csv',index=False)
    n=pl.scan_parquet(P/'XETRA.parquet').select(pl.len()).collect().item()
    l=pl.scan_parquet(P/'USA_research.parquet').select(pl.len()).collect().item()
    panel.update(xetra_rows=n,usa_rows=l)
    db=pd.read_parquet(P/'db_identifiers.parquet')
    ft=pd.read_parquet(P/'ft_meta.parquet')
    m=pd.read_parquet(B/'chart_meta.parquet')
    m=m[(m.src=='OLC')&m.key.isin(pd.read_parquet(B/'EU_series.parquet').index)]
    m[['key','symbol','venue','snapshot_listing']].merge(ft[['key','sha256']],how='left',on='key',validate='1:1').to_csv(P/'XETRA_keys.csv',index=False)
    c=pd.read_csv(P/'ariva_log.csv')
    c=c[c.bars>0]
    assert c.bars.sum()==len(pd.read_parquet(P/'ariva.parquet'))
    out=[]
    for f in R.glob('*.csv'):
        h=pd.read_csv(f,nrows=0)
        if 'sha256' not in h or 'url' not in h:continue
        for r in pd.read_csv(f).itertuples():
            if pd.isna(r.sha256):continue
            k=getattr(r,'key','panel.csv')
            out.append((k,r.url,r.sha256))
    hashes=pd.DataFrame(out,columns=['key','url','sha256']).drop_duplicates('key')
    for row in hashes.itertuples():
        with (W/row.key).open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==row.sha256,row.key
    hashes.to_csv(P/'WEB_sources.csv',index=False)
    panel['verified_files']=len(hashes)
    panel['verified_ariva_months']=len(c)
    panel['gate']='RESEARCH_ONLY'
    panel['ALFY_02']='BLOCKED'
    (R/'scope.json').write_text(json.dumps(panel,indent=2)+'\n')
    print(panel)
if __name__=='__main__':inspect()
