from online import *
import re
def run():
    prefix='https://www.ishares.com/us/literature/tax-information/'
    hf='https://huggingface.co/datasets/younginpiniti/us-stocks-daily-all/resolve/main/'
    u=dict(ssgax='https://www.ssga.com/library-content/products/fund-data/etfs/us/spdr-etf-historical-distributions.xlsx',
      black='https://www.ishares.com/us/tax-information',tax='https://www.ishares.com/us/resources/tax',
      ishtax='https://www.ishares.com/us/resources/tax-information',
      blacktax='https://www.blackrock.com/us/individual/resources/tax-information',
      vs='https://investor.vanguard.com/investor-resources-education/taxes/funds-tax-information',
      div1='https://huggingface.co/api/datasets/supersam7/stock_dividends',
      div2='https://huggingface.co/api/datasets/siddharthmb/stocks-dividends',
      us2019=prefix+'2019-ishares-distribution-summary.pdf',us2020=prefix+'2020-ishares-distribution-summary.pdf',
      us2021=prefix+'2021-ishares-distribution-summary.pdf',us2022=prefix+'2022-ishares-distribution-summary-stamped.pdf',
      us2023=prefix+'2023-ishares-distribution-summary.pdf',us2024=prefix+'2024-ishares-distribution-summary.pdf',
      us2025=prefix+'2025-ishares-distribution-summary.pdf',usfull=hf+'data/train-00000-of-00001.parquet',
      usa1=hf+json.load(open(base/'young'))['siblings'][2]['rfilename'])
    fetch(u,'distributions')
if __name__=='__main__':run()
