"""H5 issuer source audit and derived share count features; no raw redistribution."""
import argparse,hashlib,io,json,re,time
from pathlib import Path
import numpy as np,pandas as pd,requests

P=Path(__file__).resolve().parent.parent
EU=dict(EXV1=251934,EXH1=251954,EXV3=251961,EXH3=251948,EXH9=251967,EXV5=251932,EXV6=251936,EXV7=251938,EXV8=251940,EXH2=251942,EXV4=251946,EXH5=251950,EXH6=251952,EXH7=251956,EXI5=251958,EXH8=251959,EXV2=251963,EXV9=251965,SMEA=251861)
USA=dict(IHI=239516,ITA=239502,IYR=239520,QUAL=256101,HDV=239563,DGRO=264623,IVV=239726)
SPDR="DIA MDY SPY KBE KRE KIE XSD XBI XLK XLF XLE XLV XLI XLY XLP XLU XLB XRT BIL".split()
SCREENER="https://www.ishares.com/us/product-screener/product-screener-v3.1.jsn"
US_ENDPOINT="https://www.ishares.com/varnish-api/blk-one01-product-data/product-data/api/v2/get-product-data"
EU_ENDPOINT="https://www.blackrock.com/varnish-api/uk-retail01-product-data/product-data/api/v2/get-product-data"
STOP=(403,429)
def field(v):return v.get("d",v.get("r")) if isinstance(v,dict) else v
def number(x):
    if isinstance(x,dict):x=x.get("value",x.get("r"))
    try:return float(str(x).replace(",","").replace("%","").strip())
    except (ValueError,TypeError):return np.nan
def dateparse(v):
    x=pd.Series(v)
    # Issuer JSON is YYYYMMDD; Excel source may carry datetime or date strings.
    a=pd.to_datetime(x.astype(str).str.replace(r"\.0$","",regex=True),format="%Y%m%d",errors="coerce")
    b=pd.to_datetime(x,format="mixed",errors="coerce")
    return a.fillna(b).dt.tz_localize(None).dt.normalize()
def feature_table(x):
    x=x.sort_values("date").reset_index(drop=True).copy()
    assert x.date.is_unique and x.date.is_monotonic_increasing
    s=x.shares.where(x.shares.gt(0));n=x.nav.where(x.nav.gt(0))
    ls=np.log(s);ln=np.log(n)
    bad=ls.diff().abs().gt(np.log(1.25))|ln.diff().abs().gt(np.log(1.25))|x.date.diff().dt.days.gt(5)|ls.diff().isna()|ln.diff().isna()
    x["bad"]=bad
    for h in (5,21):
        x["F"+str(h)]=(ls-ls.shift(h)).where(bad.rolling(h,min_periods=h).sum().eq(0))
    x["acc"]=x.F5-(x.F21-x.F5)*5/16
    return x
def collect(out):
    out.mkdir(parents=True,exist_ok=True)
    cat=pd.read_csv(P/"u91/risultati/panieri_attivi.csv.gz")
    cat=cat[cat.ammesso.astype(str).str.lower().eq("true")].copy()
    usa=set(cat.loc[cat.market.eq("USA"),"ticker"])
    usafunds=dict(USA);ids={}
    s=requests.Session();s.headers.update({"User-Agent":"Mozilla/5.0 (compatible; ETF public data research)","Accept":"application/json, application/vnd.openxmlformats-officedocument.spreadsheetml.sheet, */*"})
    catalog_audit={}
    try:
        r=s.get(SCREENER,params={"dcrPath":"/templatedata/config/product-screener-v3/data/en/us-ishares/ishares-product-screener-backend-config","siteEntryPassthrough":"true"},timeout=(10,25))
        catalog_audit=dict(http=r.status_code,sha256=hashlib.sha256(r.content).hexdigest())
        r.raise_for_status()
        d=r.json();c=[]
        for k,p in d.items():
            if not isinstance(p,dict) or p.get("productType")!="ISHARES_FUND_DATA":continue
            t=str(field(p.get("localExchangeTicker",""))).upper()
            if t not in usa:continue
            i=int(number(p.get("portfolioId",k)));f=str(field(p.get("fundName")));isin=str(field(p.get("isin")))
            c.append(dict(ticker=t,portfolio_id=i,name=f,isin=isin))
        cc=pd.DataFrame(c);assert len(cc) and cc.ticker.is_unique
        cc.to_csv(out/"us_catalog_matches.csv",index=False);usafunds=dict(zip(cc.ticker,cc.portfolio_id));ids=dict(zip(cc.ticker,cc["isin"]));catalog_audit["matches"]=len(cc)
    except Exception as e:catalog_audit["reason"]=repr(e)[:200]
    print("CATALOG",json.dumps(catalog_audit),flush=True);(out/"catalog_audit.json").write_text(json.dumps(catalog_audit,indent=2))
    results=[];series=[];maps=[];stopped=set()
    jobs=[("ishares-us",t,i) for t,i in sorted(usafunds.items()) if t in usa]+[("ishares-eu",t,i) for t,i in sorted(EU.items())]+[("spdr-us",t,None) for t in SPDR if t in usa]
    for provider,t,i in jobs:
        row=dict(provider=provider,ticker=t,portfolio_id=i,status="FAIL")
        if provider in stopped:
            row["reason"]="skipped after HTTP access limitation";results.append(row);continue
        try:
            if provider.startswith("ishares"):
                us=provider.endswith("us")
                endpoint=US_ENDPOINT if us else EU_ENDPOINT
                params=dict(appSubType="ISHARES",appType="PRODUCT_PAGE",component="fundDownload",locale="en_US" if us else "en_GB",portfolioId=i,targetSite="us-ishares" if us else "ishares-uk",userType="individual",excludeContent="true",portfolioType="ISHARES_FUND_DATA")
                r=s.get(endpoint,params=params,timeout=(10,30));row["http"]=r.status_code
                row["sha256"]=hashlib.sha256(r.content).hexdigest();row["bytes"]=len(r.content)
                if r.status_code in STOP:stopped.add(provider)
                r.raise_for_status();d=r.json()
                points=d["componentsByNameMap"]["fundDownload"]["containersByNameMap"]["historical"]["dataPointsByNameMap"]
                v={k:x.get("value") for k,x in points.items() if isinstance(x,dict)}
                row["keys"]="|".join(sorted(v));row["column_lengths"]=json.dumps({k:len(a) for k,a in v.items() if isinstance(a,list)})
                assert isinstance(v.get("asof"),list) and isinstance(v.get("nav"),list) and isinstance(v.get("sharesOutstanding"),list),"historical NAV/shares absent"
                assert len(v["asof"])==len(v["nav"])==len(v["sharesOutstanding"]),"length mismatch"
                x=pd.DataFrame(dict(date=dateparse(v["asof"]),nav=[number(y) for y in v["nav"]],shares=[number(y) for y in v["sharesOutstanding"]]))
            else:
                u=f"https://www.ssga.com/us/en/intermediary/library-content/products/fund-data/etfs/us/navhist-us-en-{t.lower()}.xlsx"
                r=s.get(u,timeout=(10,30));row["http"]=r.status_code
                row["sha256"]=hashlib.sha256(r.content).hexdigest();row["bytes"]=len(r.content)
                if r.status_code in STOP:stopped.add(provider)
                r.raise_for_status()
                raw=pd.read_excel(io.BytesIO(r.content),header=None)
                row["first_rows"]=json.dumps(raw.head(8).fillna("").astype(str).values.tolist())[:1300]
                header=None
                for j,q in raw.head(15).iterrows():
                    cells=[str(k).strip().lower() for k in q]
                    di=next((k for k,w in enumerate(cells) if "date" in w),None)
                    ni=next((k for k,w in enumerate(cells) if w=="nav" or "net asset value" in w or "nav per share" in w),None)
                    si=next((k for k,w in enumerate(cells) if "shares outstanding" in w),None)
                    if None not in (di,ni,si):header=(j,di,ni,si);break
                assert header is not None,"missing NAV/share header"
                j,di,ni,si=header
                body=raw.iloc[j+1:]
                x=pd.DataFrame(dict(date=dateparse(body.iloc[:,di].tolist()),nav=body.iloc[:,ni].map(number).tolist(),shares=body.iloc[:,si].map(number).tolist()))
            x=x.dropna(subset=["date"]);x=x[x.date.between("2018-01-01","2026-11-02")].sort_values("date")
            row["n_dates"]=len(x);row["n_valid"]=int((x.nav.gt(0)&x.shares.gt(0)).sum());row["start"]=str(x.date.min());row["end"]=str(x.date.max());row["n_shares_unique"]=int(x.shares.nunique());row["duplicates"]=int(x.date.duplicated().sum())
            assert len(x)>=250 and row["n_valid"]>=250 and row["n_shares_unique"]>=10 and not row["duplicates"],"coverage/constant/duplicate series"
            x=feature_table(x);row["n_valid21"]=int(x.F21.notna().sum());row["jump_days"]=int(x.bad.sum())
            if provider=="ishares-eu":
                if t=="SMEA":keys=cat[cat["isin"].eq("IE00B4K48X80")&cat.market.isin(["EU","TR"])]
                else:
                    eu=cat[cat.market.eq("EU")&cat.ticker.eq(t+".DE")];assert len(eu)==1
                    keys=cat[cat["isin"].isin(eu["isin"])&cat.market.isin(["EU","TR"])]
            else:keys=cat[cat.market.eq("USA")&cat.ticker.eq(t)]
            assert len(keys)>0
            row["status"]="HISTORICAL_ONLY";row["mapped_keys"]=len(keys)
            fund=provider+":"+t
            for q in keys.itertuples():maps.append(dict(fund=fund,market=q.market,ticker=q.ticker,isin=q.isin))
            # Derive only flow features; no raw NAV/share levels leave the job.
            series.append(x[["date","F5","F21","acc","bad"]].assign(fund=fund))
        except Exception as e:row["reason"]=repr(e)[:250]
        results.append(row);print("SOURCE",json.dumps(row,default=str),flush=True);time.sleep(1.2)
    a=pd.DataFrame(results);a.to_csv(out/"source_audit.csv",index=False)
    if not series:
        print("NO_VALID_SERIES",flush=True);return
    mapping=pd.DataFrame(maps);mapping.to_csv(out/"mapping.csv",index=False)
    assert not mapping.duplicated(["market","ticker"]).any()
    f=pd.concat(series,ignore_index=True);f.to_csv(out/"derived_flows.csv.gz",index=False,compression={"method":"gzip","mtime":0})
    p=pd.read_csv(P/"direzione_affini/risultati/previsioni_full.csv.gz",parse_dates=["known","date"])
    p=p.merge(mapping,on=["market","ticker"],validate="many_to_one")
    groups={k:g.sort_values("date") for k,g in f.groupby("fund")};o=[]
    for lag in (7,14):
        for fund,g in p.groupby("fund"):
            z=g[["market","ticker","date","known","fund"]].copy();z["cutoff"]=z.known-pd.Timedelta(days=lag)
            h=groups[fund].drop(columns="fund").rename(columns={"date":"source_date"})
            z=pd.merge_asof(z.sort_values("cutoff"),h,left_on="cutoff",right_on="source_date",direction="backward",tolerance=pd.Timedelta(days=5))
            z["lag"]=lag;z["valid"]=z.F21.notna()&z.acc.notna();o.append(z)
    q=pd.concat(o,ignore_index=True);q.to_csv(out/"plan_flows.csv.gz",index=False,compression={"method":"gzip","mtime":0})
    print("PLAN_COVERAGE",q.groupby(["market","lag"]).agg(rows=("valid","size"),valid=("valid","sum"),funds=("fund","nunique")).to_string(),flush=True)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("out",type=Path);args=p.parse_args();collect(args.out)
