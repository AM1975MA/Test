from pathlib import Path
import sys
sys.path.append('../c01')
from online import fetch
from urllib.parse import quote
dolt='https://www.dolthub.com/api/v1alpha1/post-no-preference/stocks/master?q='
def query(sql):return dolt+quote(sql,safe='')
if __name__=='__main__':
    probe=dict(
      dbaws='https://s3.eu-central-1.amazonaws.com/deutsche-boerse-xetra-pds/2022-01-03/2022-01-03_BINS_XETR08.csv',
      db2='https://deutsche-boerse-xetra-pds.s3.eu-central-1.amazonaws.com/?list-type=2&max-keys=3',
      db3='https://registry.opendata.aws/deutsche-boerse-pds/',
      db4='https://deutsche-boerse-xetra-pds.s3.amazonaws.com/2021-01-04/2021-01-04_BINS_XETR08.csv',
      db5='https://api.boerse-frankfurt.de/v1/price_history?isin=IE00B5BMR087&mic=XETR&minDate=2023-12-01&maxDate=2023-12-08',
      db6='https://data.deutsche-boerse.com/',
      db7='https://www.cashmarket.deutsche-boerse.com/cash-en/Newsroom/xetra-newsboard',
      dlog=query('SELECT * FROM dolt_log LIMIT 3'),
      dlim=query('SELECT * FROM dolt_log ORDER BY date ASC LIMIT 5'),
      d0=query("SELECT * FROM ohlcv AS OF '2024-03-05' WHERE date='2024-03-04' AND act_symbol='SPY'"),
      dh=query("SELECT * FROM dolt_history_ohlcv WHERE date='2024-03-04' AND act_symbol='SPY' LIMIT 5"),
      dk=query("SELECT * FROM dolt_history_dividend WHERE act_symbol='EXI' AND ex_date='2020-12-14' LIMIT 5"),
      ddt=query("SELECT * FROM split WHERE ex_date>='2026-01-01' LIMIT 10"),
      dl=query('SHOW TABLES'),
      spli='https://www.ishares.com/us/library/tax',
      dsi='https://www.ishares.com/us/literature/tax-information/form-8937-ilcg-04-16-2021.pdf',
      pro='https://www.proshares.com/press-releases',
      vng='https://www.vanguard.com/us/products/etfs/',
      stocks='https://stockanalysis.com/etf/dsi/splits/',
      splc='https://www.splithistory.com/dsi/',
      divc='https://www.digrin.com/stocks/detail/EXI/',
      exi='https://www.ishares.com/us/products/239745/ishares-global-industrials-etf',
      isex='https://www.ishares.com/us/products/239745/ishares-global-industrials-etf/1464253357814.ajax?fileType=xls&fileName=EXI_holdings&dataType=fund',
      nas='https://api.nasdaq.com/api/quote/DSI/splits?assetclass=etf',
      spdb='https://www.ssga.com/us/en/intermediary/resources/documents/etf-dividend-distributions',
      splitshf='https://huggingface.co/api/datasets/paperswithbacktest/Stocks-Daily-Splits',
      splitslist='https://huggingface.co/api/datasets?search=stock%20splits',
      xetlist='https://huggingface.co/api/datasets?search=xetra',
      xetk='https://www.kaggle.com/api/v1/datasets/list?search=deutsche%20boerse',
      wki='https://www.etf.com/sections/etf-closures',
      issu='https://www.ishares.com/uk/individual/en/products/253743/ishares-sp-500-b-ucits-etf-acc-fund',
      etfdt='https://www.etfreplay.com/splits',
      fh='https://www.etfchannel.com/symbol/dsi/',
      nspl='https://www.dividendchannel.com/symbol/dsi/',
      trd='https://www.direxion.com/press-release',
      nas1='https://www.nasdaqtrader.com/Trader.aspx?id=ETFsNewsArchive',
      stooq='https://stooq.com/q/d/l/?s=dsi.us&i=d',
      sa='https://stockanalysis.com/etf/exi/dividend/',
      sp='https://www.stocksplithistory.com/dsi/',
      etc='https://www.etfsplits.com/',
      sc='https://companiesmarketcap.com/ishares-msci-kld-400-social-etf/stock-splits/')
    fetch(probe,'online',6)
