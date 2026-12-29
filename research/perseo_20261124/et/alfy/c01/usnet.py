from online import *
from urllib.parse import quote
def getpanel():
    url='https://huggingface.co/datasets/siddharthmb/stocks-ohlcv/resolve/main/ohlcv.csv'
    path=base/'panel.csv'
    size=1210415158
    if not path.exists():
        with urllib.request.urlopen(url,timeout=140) as r:
            print(r.status,r.headers.get('Content-Length'),flush=True)
            with (base/'panel.part').open('wb') as f:
                while data:=r.read(2**20):
                    f.write(data)
                    if f.tell()>size: raise ValueError('oversize')
                assert f.tell()==size
        (base/'panel.part').rename(path)
    with path.open('rb') as f:
        digest=hashlib.file_digest(f,'sha256').hexdigest()
    info=next(x for x in json.load(open(base/'ohlcvtree')) if x['path']=='ohlcv.csv')
    assert digest==info['lfs']['oid']
    Path('results/US_price_source.csv').write_text('url,bytes,sha256\n'+url+','+str(size)+','+digest+'\n')
def sources():
    dolt='https://www.dolthub.com/api/v1alpha1/post-no-preference/stocks/master?q='
    data={'splitfile':'https://huggingface.co/datasets/siddharthmb/stocks-splits/resolve/main/split.csv',
          'symfile':'https://huggingface.co/datasets/siddharthmb/stocks-symbols/resolve/main/symbol.csv'}
    for t,col in [('dividend','ex_date'),('split','ex_date'),('ohlcv','date')]:
        data['dolt_'+t]=dolt+quote('SELECT * FROM '+t+' ORDER BY '+col+' DESC LIMIT 10')
    fetch(data,'supplement_US')
if __name__=='__main__':
    with concurrent.futures.ThreadPoolExecutor(2) as pool:
        a=pool.submit(getpanel)
        sources()
        a.result()
