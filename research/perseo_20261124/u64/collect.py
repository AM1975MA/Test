"""Public catalogue/input recovery. Cache metadata and chart responses for reproducibility."""
import argparse
import concurrent.futures
import gzip
import json
import re
import time
import subprocess
from pathlib import Path
from urllib.parse import urlencode

import httpx
import pandas as pd
from lxml import html

BROKER="https://assets.traderepublic.com/assets/files/IT/Instrument_Universe_IT_en.pdf"
PROFILE="https://www.justetf.com/en/etf-profile.html"
CHART="https://www.justetf.com/api/etfs/{}/performance-chart"
HEADERS={"User-Agent":"ETF research data collection","Accept":"*/*"}


def parse_catalog(text):
    s=re.split(r'TRADING UNIVERSE\s*-\s*ETF\s*\n',text,maxsplit=1)
    if len(s)!=2:
        raise ValueError("Sezione ETF assente")
    rows=[]
    for page in s[1].split("\f"):
        for line in page.splitlines():
            line=line.strip()
            if not line or line.startswith(("ISIN ","____","TRADING UNIVERSE")):
                continue
            match=re.fullmatch(r'([A-Z]{2}[A-Z0-9]{9}\d)\s+(.+)',line)
            if match:
                rows.append([match[1],match[2].strip()])
            elif rows:
                rows[-1][1]+=" "+line
    return pd.DataFrame(rows,columns=["isin","broker_name"]).drop_duplicates("isin")


def get(url,params):
    for attempt in range(3):
        try:
            req=subprocess.run(["curl","-sSL","--max-time","18","-w","\n%{http_code}",url+"?"+urlencode(params)],
                               capture_output=True,check=True)
            data,status=req.stdout.rsplit(b"\n",1)
            response=httpx.Response(int(status),content=data,request=httpx.Request("GET",url))
            if response.status_code==429:
                raise RuntimeError("Il provider ha chiesto di sospendere le richieste")
            if response.status_code in (400,403,404,410,451):
                return response
            response.raise_for_status()
            return response
        except (httpx.HTTPError,TimeoutError,subprocess.SubprocessError):
            if attempt==2:
                raise
            time.sleep(2**attempt)


def read_profile(isin):
    response=get(PROFILE,{"isin":isin})
    if response.status_code!=200:
        return {"error":str(response.status_code)}
    doc=html.fromstring(response.content)
    def value(key):
        x=doc.xpath('//*[@data-testid="etf-basics_row_'+key+'"]')
        if not x:
            return ""
        children=x[0].xpath('./*')
        return ' '.join(children[-1].text_content().split()) if len(children)>=2 else ""
    title=" ".join(doc.xpath("//title/text()")).split("|")[0].strip()
    if isin not in " ".join(doc.xpath("//title/text()")) or not value("index-name"):
        return {"error":"NO_VERIFIED_INDEX"}
    return dict(name=title,index=value("index-name"),hedge_label=value("currency-hedge"),
                inception=value("launch-date"),currency=value("fund-currency"))


def read_chart(isin):
    q=dict(locale="en",currency="EUR",valuesType="MARKET_VALUE",reduceData="false",includeDividends="true",
           features="DIVIDENDS",dateFrom="2018-01-01",dateTo="2026-11-13")
    r=get(CHART.format(isin),q)
    if r.status_code!=200:
        return {"error":str(r.status_code)}
    # The returned chart has daily calendar observations. Retain the requested bounded series only.
    s=r.json().get("series",[])
    return {"series":[(v["date"],v["value"]["raw"]) for v in s if q["dateFrom"]<=v["date"]<=q["dateTo"]]} if s else {"error":"NO_SERIES"}


def collect(ids,folder,mode):
    folder.mkdir(exist_ok=True,parents=True)
    missing=[i for i in sorted(set(ids)) if not (folder/(i+".json.gz")).exists()]
    def one(isin):
        try:
            data=(read_profile if mode=="metadata" else read_chart)(isin)
        except httpx.HTTPStatusError as ex:
            data={"error":"HTTP_"+str(ex.response.status_code)+"_AFTER_RETRIES"}
        except (httpx.HTTPError,ValueError,KeyError,subprocess.SubprocessError) as ex:
            data={"error":type(ex).__name__}
        target=folder/(isin+".json.gz")
        scratch=target.with_suffix(".partial")
        with gzip.open(scratch,"wt") as f:json.dump(data,f,separators=(",",":"))
        scratch.replace(target)
        return isin,data.get("error","OK")
    with concurrent.futures.ThreadPoolExecutor(max_workers=8 if mode=="charts" else 4) as executor:
        for i,(_,status) in enumerate(executor.map(one,missing),1):
            if i%80==0 or i==len(missing):print(mode,i,len(missing),status,flush=True)


def main():
    p=argparse.ArgumentParser()
    p.add_argument("mode",choices=["metadata","charts"])
    p.add_argument("--work",type=Path,required=True)
    p.add_argument("--tickers",type=Path)
    a=p.parse_args()
    if a.mode=="metadata":
        registry=parse_catalog((a.work/"tr_it.txt").read_text())
        ref=pd.read_csv(a.work/"etfdb_basic.csv")
        ids=set(registry["isin"])-set(ref["isin"])
    else:
        ids=pd.read_csv(a.tickers)["isin"]
    collect(ids,a.work/"u64_cache"/a.mode,a.mode)


if __name__=="__main__":
    main()
