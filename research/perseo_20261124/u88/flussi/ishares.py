"""Ricostruisce le quote dai cataloghi pubblici generali iShares USA e UK."""
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
from urllib.request import Request, urlopen
import re, sys
from lxml import html
import pandas as pd

US='https://www.blackrock.com/varnish-api/blk-one01-product-data/product-data/api/v1/get-fund-document?appType=PRODUCT_PAGE&appSubType=ISHARES&targetSite=us-ishares&locale=en_US&portfolioId={}&component=fundDownload&userType=individual'
UK='https://www.blackrock.com/varnish-api/uk-retail01-product-data/product-data/api/v1/get-fund-document?appType=PRODUCT_PAGE&appSubType=ISHARES&targetSite=ishares-uk&locale=en_GB&portfolioId={}&component=fundDownload&userType=individual'
US_LIST='https://www.ishares.com/us/products/etf-investments'
UK_LIST='https://www.ishares.com/uk/product-sitemap.xml'
def fetch(url):
    req=Request(url,headers={'User-Agent':'Mozilla/5.0 (compatible; public ETF research)','Accept':'*/*'})
    with urlopen(req,timeout=22) as r:return r.read()
def catalogue(cache):
    for name,url in [('blkus',US_LIST),('ukproductmap',UK_LIST)]:
        path=cache/name
        if not path.exists():path.write_bytes(fetch(url))
    items={}
    for row in html.parse(str(cache/'blkus')).xpath('//tr[td/a[contains(@href,"/products/")]]'):
        a=row.xpath('td/a')[0]
        m=re.search(r'/products/(\d+)/',a.get('href',''))
        if m:items[('us',m[1])]=a.text_content().strip()
    for pid,slug in re.findall(r'/products/(\d{6})/([^</]+)',(cache/'ukproductmap').read_text()):
        if 'ucits-etf' in slug:items[('uk',pid)]=slug
    return [(region,pid,label) for (region,pid),label in sorted(items.items())]

def extract(cache,item):
    region,pid,label=item
    out=cache/'ish_raw'; out.mkdir(exist_ok=True)
    file=out/(region+pid+'.csv.gz'); meta=out/(region+pid+'.meta')
    if file.exists() and meta.exists():return True
    url=(US if region=='us' else UK).format(pid)
    try:
        raw=fetch(url)
        if b'<ss:Worksheet ss:Name="Historical">' not in raw:
            raise ValueError('foglio storico assente nella risposta')
        text=raw.split(b'<ss:Worksheet ss:Name="Historical">',1)[1].split(b'</ss:Worksheet>',1)[0]
        rows=re.findall(rb'<ss:Row[^>]*>(.*?)</ss:Row>',text,re.S)
        columns=[v.decode() for v in re.findall(rb'<ss:Data[^>]*>([^<]*)</ss:Data>',rows[0])]
        cols=['As Of','NAV per Share','Shares Outstanding'] if region=='us' else ['As Of','NAV','Securities In Issue','Net Assets of Share Class','Currency']
        if region=='uk' and 'Net Assets of Share Class' not in columns:
            cols[3]='Net Assets'
        which=[columns.index(c) for c in cols]
        if region=='uk':
            match=re.search(rb'>ISIN</ss:Data>.{0,220}?>([A-Z]{2}[A-Z0-9]{10})</ss:Data>',raw,re.S)
            if not match:raise ValueError('ISIN mancante')
            key=match[1].decode()
        else:key='US-TICKER-'+label
        values=[]
        for row in rows[1:]:
            cell=re.findall(rb'<ss:Data[^>]*>([^<]*)</ss:Data>',row)
            if len(cell)>max(which):values.append([cell[j].decode() for j in which])
        d=pd.DataFrame(values,columns=['date','nav','shares']+(['aum','ccy'] if region=='uk' else []))
        date_fmt='%b %d, %Y' if region=='us' else '%d/%b/%Y'
        d['date']=pd.to_datetime(d.date.str.replace('Sept','Sep',regex=False),format=date_fmt,errors='coerce')
        d=d[d.date.between('2019-09-01','2026-11-13')].copy()
        for col in ['nav','shares']+(['aum'] if region=='uk' else []):d[col]=pd.to_numeric(d[col].str.replace(',','',regex=False),errors='coerce')
        if region=='us':d['aum']=d.nav*d.shares
        ccys=d.ccy.dropna().unique() if region=='uk' else ['USD']
        if len(ccys)!=1:raise ValueError('valuta assente o variabile nel periodo')
        if d[['nav','shares','aum']].dropna().empty:raise ValueError('nessun dato nel periodo')
        d[['date','nav','shares','aum']].to_csv(file,index=False,compression={'method':'gzip','mtime':0})
        meta.write_text('\t'.join([key,label,ccys[0],url,sha256(raw).hexdigest()]))
        return True
    except Exception as exc:
        (out/(region+pid+'.error')).write_text(str(exc)[:180])
        return False
if __name__=='__main__':
    cache=Path(sys.argv[1]).resolve()
    cache.mkdir(exist_ok=True,parents=True)
    if '--campione-fissato' in sys.argv:
        manifest=pd.read_csv(Path(__file__).resolve().parent/'fonti/ISHARES.csv.gz',dtype={'product_id':str})
        items=list(manifest.loc[manifest.esito.eq('letto'),['region','product_id','label']].itertuples(index=False,name=None))
    else:
        items=catalogue(cache)
    with ThreadPoolExecutor(8) as ex:
        count=sum(ex.map(lambda item:extract(cache,item),items))
    print(count,len(items),flush=True)
