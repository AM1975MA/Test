from online_d import *
import re,json,pandas as pd
C=Path('../c01/private')
W=Path('private/web')
def links():
    x=pd.read_parquet(C/'US_events.parquet')
    s=pd.read_csv(C/'USA_series.csv')
    keys=x[x.conflict.eq(True)&x.key.isin(s.key)&x.date.ge('2020-01-02')&x.source.eq('iShares')].key.unique()
    links={k:'https://www.ishares.com'+url for url,k in re.findall(r'href="(/us/products/[0-9]+/[^"]+)">([A-Z0-9]+)</a>',(W/'active').read_text())}
    print(len(keys),set(keys)-set(links),flush=True)
    fetch({'fund_'+k:links[k] for k in sorted(keys) if k in links},'ishares',3)
if __name__=='__main__':
    if 'ref' in sys.argv:fetch(json.loads(Path('ref_urls.json').read_text()),'announcements',4)
    else:links()
