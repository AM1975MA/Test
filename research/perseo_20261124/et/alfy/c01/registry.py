from ingest import *
import openpyxl as xl,concurrent.futures
def parse(src):
    z=xl.load_workbook(open(src,'rb'),read_only=True,data_only=True)
    t=next(t for t in z if 'exchange traded funds' in t.title.lower() and 'OTC' not in t.title)
    values=t.values
    hdr=next(r for r in values if 'ISIN' in r)
    i=hdr.index('ISIN')
    def find(p):return next((k for k,x in enumerate(hdr) if x and p in str(x).lower()),None)
    m,cur,turn,inc=find('ticker'),find('trd cry'),find('xetra order book'),find('treatment')
    date=src.name[5:]
    def value(r,k):return str(r[k]).strip() if k!=None and r[k]!=None else ''
    items=[]
    for r in values:
        key=value(r,i)
        if re.fullmatch('[A-Z]{2}[A-Z0-9]{9}[0-9]',key):
            items.append([date,key,value(r,i-1),value(r,m),value(r,cur),value(r,inc),value(r,turn)])
    if len(items)<700:raise ValueError(src)
    return items
def run():
    require()
    with concurrent.futures.ProcessPoolExecutor(3) as pool:
        a=[]
        for f,rows in zip(sorted(W.glob('book_*')),pool.map(parse,sorted(W.glob('book_*')))):
            a.extend(rows)
            print(f,len(rows),flush=True)
    d=pd.DataFrame(a,columns=['period_end','key','name','ticker','currency','income','million_eur'])
    d.period_end=pd.to_datetime(d.period_end)
    d['month']=d.period_end.dt.to_period('M').astype(str)
    d.million_eur=pd.to_numeric(d.million_eur,errors='coerce')
    d['conflict']=d.duplicated(['month','key','currency'],keep=False)
    d.to_parquet(P/'db.parquet',index=False)
    base=pd.read_parquet(B/'EU_series.parquet').index
    e=pd.read_parquet(B/'xeta.parquet')
    old=e[e.termination.between(DAY,END)]
    dead=set(old['isin'])
    bars=pd.read_parquet(P/'bins.parquet')
    d['in_01B']=d.key.isin(base)
    d['termination']=d.key.isin(dead)
    d['seen_in_bins']=d.key.isin(set(bars.key))
    codes=d.groupby('key').agg(first_seen=('period_end','min'),last_seen=('period_end','max'),months=('month','nunique'),
         terminated=('termination','max'),old_price=('in_01B','max'),intraday=('seen_in_bins','max'))
    codes.to_parquet(P/'db_identifiers.parquet')
    by=d.groupby('month').agg(keys=('key','nunique'),with_prices=('in_01B','sum'),conflict=('conflict','sum'),turnover_available=('million_eur','count'))
    by.to_csv(R/'db_months.csv')
    info=dict(months=len(by),first=by.index[0],last=by.index[-1],isins=len(codes),
         documented_terminations=len(dead&set(d.key)),terminations_with_intraday=len(dead&set(bars.key)),
         not_in_01B=len(set(d.key)-set(base)),EUR_trades_outside_01B=len(set(bars.key)-set(base)))
    print(info)
    (R/'registry.json').write_text(json.dumps(info,indent=2)+'\n')
if __name__=='__main__':run()
