from online import *
import re
def run():
    u='https://www.cashmarket.deutsche-boerse.com/cash-en/Data-Tech/statistics/etf-etp-statistics/4090830!search?pageNum={}&hitsPerPage=10&sort=sDate%20desc'
    h='https://huggingface.co/api/datasets/'
    hf='https://huggingface.co/datasets/etfiq/etfiq-us-etf-data/resolve/main/'
    a={'stat'+str(i):u.format(i) for i in range(1,10)}
    a.update(funds=hf+'funds.json',screen=hf+'screener.json',young=h+'younginpiniti/us-stocks-daily-all',vessel=h+'vessel888/us-stocks-daily-all',
      sip=h+'d-massive/flat_files_us_stocks_sip', etfn='https://www.kaggle.com/api/v1/datasets/view/mollqueena/us-stocks-etfs-1-minute-and-daily-bars',
      dividends=h+'?search=dividends&limit=100', actions=h+'?search=yfinance&limit=100',
      splitmeta=h+'?search=stock-split&limit=100',kagOHLC='https://www.kaggle.com/api/v1/datasets/list?search=etfs%20prices')
    fetch(a,'external',3)
    docs={}
    for file in [base/'dehist',*sorted(base.glob('stat[0-9]'))]:
        for url in re.findall('href="(.*?)"',file.read_text()):
            m=re.search(r'/data/(20\d{6})[^/]*\.xlsx?',url)
            if m and m[1]>='20191201' and m[1]<='20261102':
                docs['book_'+m[1]]=urllib.parse.urljoin(u,url)
    fetch(docs,'exchange',3)
if __name__=='__main__':run()
