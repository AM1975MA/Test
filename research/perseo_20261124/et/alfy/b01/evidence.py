"""Independent accession, calendar, event and source coverage checks."""
from raw import *
from venues import inventory
from datetime import datetime
import subprocess,sys,re
from xml.etree import ElementTree as ET
from asof import reg_us

def validate_official():
    manifest={}
    for fn in ['check','esma_month','esma_week','retry_firds','ncen','us2021','web']:
        t=pd.read_csv('results/'+fn+'.csv',dtype=str)
        for row in t.itertuples():
            if row.status=='200':manifest[row.name]=row.sha256
    assert set(inventory())<=set(manifest)
    for k,v in manifest.items():
        with (root/k).open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==v,k
    q=pd.read_parquet(P/'xeta.parquet')
    assert set(q.snapshot.dt.strftime('%Y%m%d'))=={n[9:17] for n in inventory()}
    assert q.duplicated(['snapshot','isin']).sum()==0
    docs=sorted(inventory())
    for name in [docs[0],docs[len(docs)//2],docs[-1]]:
        codes=[]
        with zipfile.ZipFile(root/name) as z:
            stream=z.open(z.namelist()[0])
            for _,el in ET.iterparse(stream):
                if not el.tag.endswith('}RefData'):continue
                if el.findtext('{*}TradgVnRltdAttrbts/{*}Id')=='XETA' and el.findtext('{*}FinInstrmGnlAttrbts/{*}ClssfctnTp','').startswith('CE'):
                    codes.append(el.findtext('{*}FinInstrmGnlAttrbts/{*}Id'))
                el.clear()
        day=pd.Timestamp(name[9:17])
        assert sorted(codes)==sorted(q.loc[q.snapshot==day,'isin'])
    # Never infer termination from absence in a later file.
    act=q[q.observed_active]
    early=act.groupby('isin').snapshot.min()
    term=q[q.termination.between(DAY,END)]
    t=term['isin'].map(early)<term.termination
    eu=dict(active_ids=int(len(early)),last_live=int(act[act.snapshot==q.snapshot.max()]['isin'].nunique()),
            explicit=int(term['isin'].nunique()),prior_to_term=int(term.loc[t,'isin'].nunique()),
            missing_first=int(q['first'].isna().sum()))
    assert eu['active_ids']==json.load(open('results/firds.json'))['unique']
    return eu
def compare():
    # Compare US quotes only where both files have the same ticker and same trading date.
    # This can expose ticker reuse. It cannot certify raw identity.
    q=pd.read_parquet(P/'us_sources.parquet')
    q=q[q.date.between(DAY,END)&~q.dup]
    meta=pd.read_parquet(P/'chart_meta.parquet')
    other=pd.read_parquet(P/'chart_prices.parquet')
    d=other.merge(meta[meta.src=='W18_USA'][['rid','symbol','src']],on='rid')
    q=pd.concat([q,d[d.date.between(DAY,END)]],ignore_index=True)
    j=[]
    for src,ref in [('US2021','us_prices'),('US2021','YFcache'),('YFcache','us_prices'),
                    ('W18_USA','us_prices'),('W18_USA','US2021')]:
        both=q[q.src==src].merge(q[q.src==ref],on=['date','symbol'],validate='one_to_one')
        pair=both[(both.close_x>0)&(both.close_y>0)]
        j.append(dict(left=src,right=ref,tickers=pair.symbol.nunique(),pairs=len(pair),
           price_diff_1pct=int((np.abs(pair.close_x/pair.close_y-1)>.01).sum()),
           volume_diff=int((pair.volume_x!=pair.volume_y).sum())))
    pd.DataFrame(j).to_csv('results/us_comparisons.csv',index=False)
    new=pd.read_parquet(P/'USA_series.parquet')
    h=pd.read_parquet(P/'sec_reports.parquet')
    h=h[h.FUND_TICKER_SYMBOL.ne('')].copy()
    first=h.groupby('FUND_TICKER_SYMBOL').FILING_DATE.min()
    counts=h.groupby('FUND_TICKER_SYMBOL').SERIES_ID.nunique()
    first_term=pd.read_parquet(P/'sec_terminations.parquet')
    matched=h[(h.FUND_TICKER_SYMBOL.isin(new.index))&(h.FUND_TICKER_SYMBOL.map(counts)==1)]
    closed=matched[matched.SERIES_ID.isin(first_term.SERIES_ID)]
    # First and last sample dates from instrument-level observed quotes for descriptive coverage.
    chosen=q.loc[q.src.eq(q.symbol.map(new.source))&q.close.gt(0)&q.volume.gt(0)]
    limits=chosen.groupby('symbol').date.agg(['min','max'])
    us=dict(has2026=int(limits['max'].ge('2026-01-01').sum()),ends2021=int(limits['max'].lt('2022-01-01').sum()),
        symbols_single_id=int((new.index.map(counts)==1).sum()),symbols_with_termination_and_unique_id=int(closed.FUND_TICKER_SYMBOL.nunique()),
        multiple_ids=int((new.index.map(counts)>1).sum()),missing_id=int(new.index.map(counts).isna().sum()),
        with_event_provider=int((new.valid_events>0).sum()))
    counts_table=new[['source','observed','reference','liquid','valid_events','check']].copy()
    counts_table['n_sec_ids']=counts.reindex(new.index).fillna(0).astype(int)
    counts_table['first_disclosure']=first.reindex(new.index)
    counts_table['first_bar']=limits['min'].reindex(new.index)
    counts_table['last_bar']=limits['max'].reindex(new.index)
    counts_table.to_parquet(P/'us_coverage.parquet')
    return us
def tr_review():
    y=pd.read_csv('results/TR_daily.csv',parse_dates=['date'])
    period=np.where(y.date<'2021-12-16','pre_launch','from_launch')
    y['period']=period
    y.groupby('period').agg(sessions=('date','size'),first=('date','min'),last=('date','max'),
        median_1m=('liquid','median'),median_after_clones=('after_clones','median')).to_csv('results/TR_launch.csv')
    x=pd.read_parquet(P/'TR_948.parquet')
    x['period']=np.where(x.signal<'2021-12-16','pre_launch','from_launch')
    pd.crosstab(x.period,x.category_with_zero).to_csv('results/TR_alerts_after_launch.csv')
    a=pd.read_parquet(P/'chart_meta.parquet')
    launch='2021-12-16'
    return dict(pre_launch_sessions=int((y.date<launch).sum()),pre_launch_alerts=int((x.signal<launch).sum()),
        alerts_eligible_by_adv_only=int((x.source_adv>=C['adv_min']).sum()),
        possible_after_launch_and_positive_volume=int(((x.signal>=launch)&x.category_with_zero.eq('still_above')).sum()),
        missing_events_in_raw_archive=int(a.orphan.sum()),duplicates=int(a.duplicates.sum()),off_calendar=int(a.off.sum()))
if __name__=='__main__':
    require()
    eu=validate_official()
    us=compare()
    tr=tr_review()
    s=dict(EU=eu,USA=us,TR=tr)
    print(s)
    Path('results/independent.json').write_text(json.dumps(s,indent=2)+'\n')
