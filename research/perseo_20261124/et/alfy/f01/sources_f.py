from extend import fetch
from noise_f import green
if __name__=='__main__':
    green()
    urls={'neos':'https://neosfunds.com/QQQH/',
          'finra':'https://cdn.finra.org/equity/regsho/daily/CNMSshvol20250221.txt',
          'finra20':'https://cdn.finra.org/equity/regsho/daily/CNMSshvol20250220.txt',
          'finra24':'https://cdn.finra.org/equity/regsho/daily/CNMSshvol20250224.txt',
          'finrasmh':'https://cdn.finra.org/equity/regsho/daily/CNMSshvol20230502.txt',
          'xetra':'https://mds.deutsche-boerse.com/mds-en/historical-data/marketplace',
          'norgate':'https://norgatedata.com/prices.php',
          'stooq':'https://stooq.com/q/d/l/?s=qqqh.us&i=d&d1=20250220&d2=20250224',
          'stocks':'https://stockanalysis.com/etf/qqqh/history/',
          'fund':'https://www.statmuse.com/money/ask/qqqh-price-on-february-21-2025',
          'chart':'https://www.barchart.com/etfs-funds/quotes/QQQH/historical-prices',
          'hist':'https://www.statmuse.com/money/ask/qqqh-stock-price-in-february-2025',
          'chart2':'https://stockscan.io/stocks/QQQH/price-history',
          'hf':'https://huggingface.co/api/datasets?search=US%20etfs&limit=30'}
    fetch(urls,'further',4)
