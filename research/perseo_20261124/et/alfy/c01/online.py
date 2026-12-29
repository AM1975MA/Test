from pathlib import Path
import urllib.request,urllib.parse,concurrent.futures,hashlib,time,csv,json
base=Path('private/web')
base.mkdir(parents=True,exist_ok=True)
def get(it):
    k,u=it
    file=base/k
    try:
        if not file.exists():
            with urllib.request.urlopen(u,timeout=32) as f:
                if int(f.headers.get('Content-Length',0))>500_000_000: raise ValueError('oversize')
                data=f.read(500_000_001)
                if len(data)>500_000_000:raise ValueError('oversize')
                file.write_bytes(data)
        with file.open('rb') as f:sha=hashlib.file_digest(f,'sha256').hexdigest()
        out=[k,u,200,file.stat().st_size,sha]
    except Exception as e:out=[k,u,str(e)[:80],0,'']
    print(k,out[2],out[3],flush=True)
    return out
def fetch(d,name,workers=4):
    with concurrent.futures.ThreadPoolExecutor(workers) as pool:
        a=list(pool.map(get,d.items()))
    with open('results/'+name+'.csv','w') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['key','url','status','bytes','sha256']);w.writerows(a)
    return a
if __name__=='__main__':
    fetch(dict(hf='https://huggingface.co/api/datasets/thecharttruth/etf-data',
        etfus='https://huggingface.co/datasets/thecharttruth/etf-data/resolve/main/etf_daily_prices.parquet',
        etfmeta='https://huggingface.co/api/datasets?search=etf&limit=100',
        stockmeta='https://huggingface.co/api/datasets?search=stock%20prices&limit=100',
        kaggle_etf='https://www.kaggle.com/api/v1/datasets/list?search=etf',
        kaggle_xetra='https://www.kaggle.com/api/v1/datasets/list?search=xetra',
        etfmarket='https://marketparquet.com/data/etfs',
        deutsche='https://www.cashmarket.deutsche-boerse.com/cash-en/Data-Tech/statistics/market-data',
        german='https://www.cashmarket.deutsche-boerse.com/cash-de/Handel/Handelbare-Werte-Xetra/Downloads/xetra-downloads',
        sxr8='https://live.deutsche-boerse.com/en/etf/ishares-core-s-p-500-ucits-etf-usd-acc/historical-prices-and-volumes',
        xprice='https://api.boerse-frankfurt.de/v1/data/price_history?isin=IE00B5BMR087&mic=XETR&minDate=2023-12-01&maxDate=2023-12-08',
        ft='https://markets.ft.com/data/etfs/tearsheet/historical?s=SXR8:GER:EUR',
        yahoo='https://query1.finance.yahoo.com/v8/finance/chart/SXR8.DE?range=10y&interval=1d&events=div%2Csplits',
        justetf='https://www.justetf.com/api/etfs/IE00B5BMR087/performance-chart?locale=en&currency=EUR&valuesType=MARKET_VALUE&dateFrom=2023-12-01&dateTo=2023-12-07',
        stooq='https://stooq.com/q/d/l/?s=sxr8.de&i=d',
        ariva='https://www.ariva.de/etf/ishares-core-s-p-500-ucits-etf-usd-acc/kurse/historische-kurse?boerse_id=6&month=2023-12-31',
        us='https://api.nasdaq.com/api/quote/SPY/dividends?assetclass=etf',
        spl='https://www.splithistory.com/spy/',
        ish='https://www.ishares.com/us/products/239726/ishares-core-sp-500-etf/1464253357814.ajax?fileType=xls&fileName=iShares-Core-SP-500-ETF&dataType=fund',
        xetracsv='https://www.cashmarket.deutsche-boerse.com/cash-en/trading/Tradable-Instruments-Xetra/xetra',
        fond='https://www.finanzen.net/etf/kurse/ishares-core-sp-500-etf-ie00b5bmr087',
        sec='https://www.sec.gov/files/company_tickers_mf.json',
        ssga='https://www.ssga.com/us/en/intermediary/etfs/library-content/products/fund-docs/etfs/us/information-schedules/spdr-etf-historical-distributions.xlsx',
        xetraarchive='https://data.deutsche-boerse.com/downloads/etf-and-etp'),
        'online')
