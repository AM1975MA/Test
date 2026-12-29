"""Write research views without overwriting the 01C columns or filling missing market bars."""
from common import *
def write(m):
    usa=m=='USA'
    file=Q/('USA_research.parquet' if usa else 'XETRA.parquet')
    raw=pl.scan_parquet(file)
    tick='ticker' if usa else 'isin'
    price=raw.collect_schema()
    dtype=price['date']
    def enrich(z,k='date'):
        nonlocal raw
        if isinstance(z,pd.DataFrame):z=pl.from_pandas(z).lazy()
        z=z.rename({'key':tick,k:'date'}).with_columns(pl.col('date').cast(dtype))
        raw=raw.join(z,on=[tick,'date'],how='left',validate='m:1',maintain_order='left')
    if usa:
        cash=pl.scan_parquet(P/'USA_cash.parquet').select('date','key',pl.col('research_amount').alias('cash_research_D'),
              'post_cutoff_scale',pl.col('source').alias('source_01C_event'),'vendor_update')
        enrich(cash)
        s=pd.read_csv(P/'USA_splits.csv',parse_dates=['date','effective'])
        enrich(s[['key','date','status','ratio']].rename(columns={'status':'action_review','ratio':'factor_as_reported'}))
        events=pd.read_csv(P/'split_prices.csv',parse_dates=['effective'])
        enrich(events[['key','effective','confirmed_factor','scale_unresolved','basis_original']],'effective')
        en=pd.read_csv(P/'USA_terminal.csv',parse_dates=['day'])
        # No ticker-only assignment of a liquidation price.
        en=en[en.aligned_month]
        enrich(en[['key','day','official_close','evidenced_last_price','quality']].rename(columns={'quality':'terminal_evidence'}),'day')
        y=pl.scan_parquet(P/'USA_event_windows.parquet').select(pl.col('ticker').alias('key'),'date','split_in_21','split_in_253')
        enrich(y)
        raw=raw.with_columns(pl.col('split_in_21','split_in_253').fill_null(False))
        raw=raw.with_columns((pl.col('liquid_research')&~pl.col('split_in_253')).alias('liquid_sensitivity_D'))
    else:
        z=pd.read_csv('scale.csv',parse_dates=['first_new_unit'])
        z=z[z.key.str.len().eq(12)].rename(columns={'factor':'confirmed_factor'})
        enrich(z[['key','first_new_unit','confirmed_factor']],'first_new_unit')
        u=pl.scan_parquet(P/'XETRA_windows.parquet').select('date',pl.col('isin').alias('key'),'event_gap','split_window','ready_sensitivity')
        enrich(u)
    dest=P/(m+'_research_D.parquet')
    raw=raw.with_columns(pl.lit(False).alias('approved_for_model'))
    raw.sink_parquet(dest,compression='zstd',engine='in-memory')
    out=pl.scan_parquet(dest)
    # Compare every original column, including nulls. Original row order is retained.
    before=pl.scan_parquet(file)
    for cols in [list(price)[i:i+4] for i in range(0,len(price),4)]:
        assert before.select(cols).collect().equals(out.select(cols).collect()),cols
    assert out.select(pl.col('approved_for_model').sum()).collect().item()==0
    return dict(rows=out.select(pl.len()).collect().item(),events=out.select(pl.col('confirmed_factor').count()).collect().item(),columns_preserved=len(price))
if __name__=='__main__':
    setup()
    js('views',{m:write(m) for m in ['XETRA','USA']})
