from online import *
if __name__=='__main__':
    ar='https://www.ariva.de'
    dates='/kurse/historische-kurse?boerse_id=45&month=2023-12-31'
    h='https://huggingface.co/api/datasets/'
    k='https://www.kaggle.com/api/v1/datasets/'
    xe='https://www.cashmarket.deutsche-boerse.com'
    fetch(dict(etfiq=h+'etfiq/etfiq-us-etf-data',fmetadata='https://huggingface.co/datasets/thecharttruth/etf-data/resolve/main/instrument_metadata.parquet',
      dehist=xe+'/cash-en/Data-Tech/statistics/etf-etp-statistics',
      xetra=xe+'/resource/blob/1528/2c43aa8de36aa91bb82252ec52a056d1/data/t7-xetr-allTradableInstruments.csv',
      ar45=ar+'/etf/ishares-core-s-p-500-ucits-etf-usd-acc'+dates,
      arisin=ar+'/etf/IE00B4L5Y983'+dates,
      arquery=ar+'/search/search.m?searchname=IE00B4L5Y983',
      arlist=ar+'/etf/etf-suche',
      maps=ar+'/sitemap.xml',
      etflist=ar+'/etf',
      usinfo=k+'view/liewyousheng/historical-etf',xinfo=k+'view/laxmsun/xetra-stocks',
      us500=k+'download/liewyousheng/historical-etf?datasetVersionNumber=3',
      spdr=k+'download/guillemservera/spdr-sector-etfs?datasetVersionNumber=187',
      fullx=k+'download/laxmsun/xetra-stocks?datasetVersionNumber=1',
      ishare='https://www.ishares.com/us/products/etf-investments',
      usdiv='https://www.ssga.com/us/en/intermediary/resources/documents/dividend-distributions',
      dcl='https://www.digrin.com/stocks/detail/SPY/',
      dataeu='https://www.justetf.com/en/etf-profile.html?isin=IE00B4L5Y983',
      hfus=h+'no-ry/world-stock-prices-daily-updating',hfmore=h+'?search=us_stocks&limit=100',
      ky=k+'list?search=dividends',extra=k+'list?search=etf%20dividends',
      split='https://www.splithistory.com/qqq/',
      hist='https://stockanalysis.com/etf/spy/dividend/'),'more',workers=5)
