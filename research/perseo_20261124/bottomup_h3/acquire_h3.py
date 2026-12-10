"""H2 corrected acquisition. Accounting-unit reconciliation, no parameter change.
Original immutable acquire.py remains. Not certified PIT; no trading decisions.
"""
import argparse, csv, hashlib, json, math, re, time
from pathlib import Path
import numpy as np
import pandas as pd
import requests

HERE=Path(__file__).resolve().parent
PROJECT=HERE.parent
FUNDS=dict(EXV1=251934,EXH1=251954,EXV3=251961,EXH3=251948,EXH9=251967,EXV5=251932,EXV6=251936,EXV7=251938,EXV8=251940,EXH2=251942,EXV4=251946,EXH5=251950,EXH6=251952,EXH7=251956,EXI5=251958,EXH8=251959,EXV2=251963,EXV9=251965)
DATES=["2022-12-30","2023-06-30","2023-12-29","2024-06-28","2024-12-30","2025-06-30","2025-12-30","2026-06-30","2026-09-30"]
ENDPOINT="https://www.blackrock.com/varnish-api/uk-retail01-product-data/product-data/api/v2/get-product-data"
SUFFIX={}
for suff,names in {
".L":["London Stock Exchange","London Stock Exchange-Sets","XLON"],
".DE":["Xetra","Deutsche Boerse Ag","Deutsche Boerse Xetra","XETR"],
".HM":["Hanseatische Wertpapierboerse Hamburg"],".DU":["Boerse Duesseldorf"],".MU":["Boerse Muenchen"],".F":["Frankfurt Stock Exchange"],
".PA":["Nyse Euronext - Euronext Paris","Euronext Paris","XPAR"],
".MI":["Borsa Italiana","XMIL"],".AS":["Euronext Amsterdam","Nyse Euronext - Euronext Amsterdam","XAMS"],
".MC":["Bolsa De Madrid","Bolsa Madrid","Bolsas Y Mercados Espanoles","Bme Bolsas Y Mercados Espanoles","XMAD"],
".SW":["Six Swiss Exchange","Six Swiss Exchange Ag","Swiss Exchange","XSWX","XVTX"],
".BR":["Nyse Euronext - Euronext Brussels","Euronext Brussels","XBRU"],".ST":["Stockholm Stock Exchange","Nasdaq Stockholm","XSTO"],
".HE":["Nasdaq Helsinki","Helsinki Stock Exchange","Nasdaq Omx Helsinki Ltd.","XHEL"],
".CO":["Copenhagen Stock Exchange","Nasdaq Copenhagen","Omx Nordic Exchange Copenhagen A/S","XCSE"],
".OL":["Oslo Stock Exchange","Oslo Bors","Oslo Bors Asa","XOSL"],".LS":["Nyse Euronext - Euronext Lisbon","Euronext Lisbon","XLIS"],
".VI":["Vienna Stock Exchange","Wiener Boerse Ag","XWBO"],".WA":["Warsaw Stock Exchange","Warsaw Stock Exchange/Equities/Main Market","XWAR"],
".PR":["Prague Stock Exchange","XPRA"],".AT":["Athens Stock Exchange","Athens Exchange S.A. Cash Market","XATH"],
".IR":["Irish Stock Exchange","Irish Stock Exchange - All Market","XDUB"],"":["Nasdaq","Nasdaq Stock Market","Nasdaq/Ngs (Global Select Market)","New York Stock Exchange Inc.","Nyse","XNYS","XNAS"]
}.items():
    for name in names:SUFFIX[name.casefold()]=suff

def number(x):
    if isinstance(x,dict):x=x.get("value")
    try:return float(str(x).replace(",","").replace("%","").strip())
    except (ValueError,TypeError):return np.nan

def isin_ok(x):
    if not re.fullmatch(r"[A-Z]{2}[A-Z0-9]{9}[0-9]",x):return False
    s="".join(str(ord(c)-55) if c.isalpha() else c for c in x)
    return sum(int(z)*(1+(i%2))//10+int(z)*(1+(i%2))%10 for i,z in enumerate(reversed(s)))%10==0

def symbol(ticker,exchange):
    e=exchange.casefold().strip()
    if e not in SUFFIX or not ticker or ticker in ("-","N/A"):return ""
    t=ticker.strip().upper().rstrip(".").replace(".","-").replace(" ","-")
    return t+SUFFIX[e] if re.fullmatch(r"[A-Z0-9-]+",t) else ""

def collect(out):
    catalog=pd.read_csv(PROJECT/"u91/risultati/panieri_attivi.csv.gz")
    cat=catalog[(catalog.market=="EU")&catalog.ticker.isin([f+".DE" for f in FUNDS])][["ticker","isin"]]
    assert len(cat)==len(FUNDS) and cat.ticker.is_unique
    cat.to_csv(out/"fund_catalog.csv",index=False)
    s=requests.Session();s.headers.update({"User-Agent":"Mozilla/5.0 (compatible; ETF source research)","Accept":"application/json, text/plain, */*"})
    allrows=[];audit=[]
    for f,id in sorted(FUNDS.items()):
        for day in DATES:
            a={"fund":f,"portfolio_id":id,"requested":day,"status":"FAIL","publication_verified":False}
            try:
                params=dict(portfolioId=id,portfolioType="ISHARES_FUND_DATA",appType="PRODUCT_PAGE",appSubType="ISHARES",targetSite="ishares-uk",locale="en_GB",userType="individual",component="holdings",asOfDate=day.replace("-",""))
                r=s.get(ENDPOINT,params=params,timeout=(8,15));a["http"]=r.status_code
                a["sha256"]=hashlib.sha256(r.content).hexdigest();r.raise_for_status()
                d=r.json()["componentsByNameMap"]["holdings"]["containersByNameMap"]["all"]["dataPointsByNameMap"]
                v={k:x.get("value") for k,x in d.items() if isinstance(x,dict)}
                a["actual"]=str(v["asOfDate"]);assert a["actual"]==day.replace("-",""),"date mismatch"
                cols=["ticker","exchange","isin","assetClass","holdingPercent","marketCurrencyCode","unitPrice","marketValue","unitsHeld"]
                assert all(isinstance(v.get(k),list) for k in cols)
                assert len({len(v[k]) for k in cols})==1
                q=pd.DataFrame({k:v[k] for k in cols});q["w"]=q.holdingPercent.map(number)
                assert q.w.notna().all(),"non-numeric weight"
                total=q.w.sum();q=q[q.assetClass.astype(str).str.casefold().eq("equity")&q.w.gt(0)].copy()
                q["isin"]=q["isin"].fillna("").astype(str).str.strip().str.upper()
                q["valid_id"]=q["isin"].map(isin_ok)
                equity=q.w.sum();id_weight=q.loc[q.valid_id,"w"].sum()
                a.update(n_equity=len(q),total_weight=float(total),equity_weight=float(equity),isin_coverage=float(id_weight/equity) if equity else 0,duplicates=int(q.loc[q.valid_id,"isin"].duplicated().sum()))
                assert 95<=total<=105 and equity>=80 and len(q)>=10 and a["isin_coverage"]>=.95 and not a["duplicates"],"snapshot QA"
                # Nasdaq Omx Nordic is a multi-country label, route only SEK to Stockholm.
                # All mapped rows still require independent same-date accounting QC.
                q["symbol"]=[symbol(str(t or ""),"Stockholm Stock Exchange" if str(e or "").strip().casefold()=="nasdaq omx nordic" and str(cc).strip().upper()=="SEK" else str(e or "")) if ok else "" for t,e,cc,ok in zip(q.ticker,q.exchange,q.marketCurrencyCode,q.valid_id)]
                q["currency"]=q.marketCurrencyCode.astype(str).str.upper().replace({"GBX":"GBP","GBp":"GBP"})
                q["unit_price"]=q.unitPrice.map(number)
                q["base_price"]=q.marketValue.map(number)/q.unitsHeld.map(number).where(q.unitsHeld.map(number)>0)
                q["fund"]=f;q["snapshot"]=day
                a.update(status="HISTORICAL_ONLY",venue_mapping_weight=float(q.loc[q.symbol.ne(""),"w"].sum()/equity))
                allrows.append(q[["fund","snapshot","isin","ticker","exchange","symbol","currency","unit_price","base_price","w"]])
            except Exception as e:a["reason"]=repr(e)[:200]
            audit.append(a);print("HOLDINGS",json.dumps(a),flush=True);time.sleep(1.2)
            if a.get("http") in (403,429):
                print("Source access limited; stop further requests",flush=True);break
        else:continue
        if a.get("http") in (403,429):break
    pd.DataFrame(audit).to_csv(out/"snapshot_audit.csv",index=False)
    if not allrows:return pd.DataFrame()
    h=pd.concat(allrows,ignore_index=True);valid=h.symbol.ne("")
    ambiguous=h.loc[valid].groupby("symbol")["isin"].nunique();ambiguous=ambiguous[ambiguous>1].index
    h["ambiguous"]=h.symbol.isin(ambiguous);h.loc[h.ambiguous,"symbol"]=""
    h.to_csv(out.parent/"holdings_work.csv.gz",index=False)
    h.groupby(["fund","snapshot"]).agg(equity_weight=("w","sum"),n=("isin","size"),n_mapped=("symbol",lambda x:x.ne("").sum()),n_ambiguous=("ambiguous","sum")).reset_index().to_csv(out/"mapping_counts.csv",index=False)
    return h

def prices(h,out):
    import yfinance as yf
    symbols=sorted(set(h.loc[h.symbol.ne(""),"symbol"]))
    fx={c:"EUR"+c+"=X" for c in sorted(set(h.currency)) if c!="EUR" and re.fullmatch(r"[A-Z]{3}",c)}
    tickers=sorted(set(symbols+list(fx.values())+["EXSA.DE"]));records=[];chunks=[]
    print("QUOTE_REQUESTS",len(symbols),len(fx),flush=True)
    for i in range(0,len(tickers),32):
        chunk=tickers[i:i+32]
        try:
            d=yf.download(chunk,start="2022-01-01",end="2026-12-11",auto_adjust=False,actions=True,group_by="ticker",threads=4,progress=False,timeout=12)
        except Exception as e:
            print("QUOTE_BATCH_ERROR",repr(e)[:180],flush=True);d=pd.DataFrame()
        for t in chunk:
            x=d[t] if not d.empty and isinstance(d.columns,pd.MultiIndex) and t in d.columns.get_level_values(0) else pd.DataFrame()
            if "Close" in x and "Adj Close" in x:
                x=x[["Open","Close","Adj Close"]+(["Stock Splits"] if "Stock Splits" in x else [])].dropna(subset=["Close","Adj Close"],how="all").copy();x.index=pd.DatetimeIndex(x.index).tz_localize(None).normalize()
                x=x[~x.index.duplicated(keep=False)];x=x[(x.Close>0)&(x["Adj Close"]>0)]
            else:x=pd.DataFrame(columns=["Close","Adj Close"])
            records.append(dict(symbol=t,n=len(x),first=str(x.index.min()) if len(x) else "",last=str(x.index.max()) if len(x) else ""))
            if len(x):
                x=x.rename_axis("date").reset_index().assign(symbol=t);chunks.append(x)
        print("QUOTE_BATCH",i,len(chunk),"successful",sum(x["n"]>0 for x in records[-len(chunk):]),flush=True)
        time.sleep(1.2)
        if i==0 and not any(r["n"]>0 for r in records):
            print("No usable quotes in first batch; halt instead of repeated requests",flush=True);break
    pd.DataFrame(records).to_csv(out/"quote_audit.csv",index=False)
    if not chunks:return {},fx
    z=pd.concat(chunks,ignore_index=True)
    z.to_csv(out.parent/"prices_work.csv.gz",index=False)
    return {t:g.set_index("date").sort_index() for t,g in z.groupby("symbol")},fx

def compute(h,px,fx,out):
    import exchange_calendars as xc
    cal=xc.get_calendar("XETR",start="2022-10-01",end="2026-11-03")
    sessions=pd.DatetimeIndex(cal.sessions).tz_localize(None)
    p=pd.read_csv(PROJECT/"direzione_affini/risultati/previsioni_full.csv.gz",parse_dates=["date","known"])
    p=p[p.market.eq("EU")&p.ticker.isin([f+".DE" for f in FUNDS])&p.known.ge("2023-01-01")]
    h["snapshot"]=pd.to_datetime(h.snapshot)
    groups={(f,d):g for (f,d),g in h.groupby(["fund","snapshot"])}
    snapshots={f:sorted(g.snapshot.unique()) for f,g in h.groupby("fund")}
    def value(t,d,col):
        if t not in px:return np.nan,None
        z=px[t];i=z.index.searchsorted(d,side="right")-1
        if i<0 or (d-z.index[i]).days>3:return np.nan,None
        return float(z.iloc[i][col]),z.index[i]
    def eur(t,c,d):
        v,ts=value(t,d,"Adj Close")
        if not np.isfinite(v):return np.nan,None
        if c=="EUR":return v,ts
        fxv,_=value(fx.get(c,""),ts,"Close")
        return (v/fxv,ts) if np.isfinite(fxv) and fxv>0 else (np.nan,None)
    identity={};id_audit=[]
    # Issuer unitPrice = marketValue / unitsHeld in EUR (forensic audit 231/231).
    # All prices compared on the SAME date and in the SAME unit of account.
    # A recorded split can reconcile a split-adjusted vendor Close. Never search an arbitrary factor.
    for q in h.itertuples():
        k=(q.fund,q.snapshot,q.isin);v,ts=value(q.symbol,q.snapshot,"Close")
        fxv,fxdate=(1.,q.snapshot) if q.currency=="EUR" else value(fx.get(q.currency,""),q.snapshot,"Close")
        scale=.01 if q.symbol.endswith(".L") and q.currency=="GBP" else 1.
        state="UNRESOLVED";direct=np.nan;split=1.;old=False;available=bool(ts==q.snapshot and np.isfinite(v) and v>0)
        if available and np.isfinite(q.unit_price) and q.unit_price>0:
            ratios=[v/q.unit_price]
            if q.currency=="GBP":ratios += [ratios[0]*100,ratios[0]/100]
            old=any(.95<=r<=1.05 for r in ratios)
        if not available:state="NO_SAME_DATE_QUOTE"
        elif not (fxdate==q.snapshot and np.isfinite(fxv) and fxv>0):state="NO_SAME_DATE_FX"
        elif not (np.isfinite(q.unit_price) and np.isfinite(q.base_price) and q.unit_price>0 and q.base_price>0 and .99<=q.unit_price/q.base_price<=1.01):state="ISSUER_ACCOUNTING_MISMATCH"
        else:
            direct=v*scale/fxv/q.base_price
            if .95<=direct<=1.05:state="EUR_DIRECT"
            else:
                x=px.get(q.symbol)
                if x is not None and "Stock Splits" in x:
                    events=x.loc[x.index>q.snapshot,"Stock Splits"].dropna()
                    split=float(events[events.gt(0)].prod())
                    if split!=1 and .95<=direct*split<=1.05:state="EUR_EXPLICIT_SPLIT"
                if state=="UNRESOLVED":state="PRICE_MISMATCH"
        identity[k]=state in ("EUR_DIRECT","EUR_EXPLICIT_SPLIT")
        id_audit.append(dict(fund=q.fund,snapshot=q.snapshot,currency=q.currency,weight=q.w,state=state,old_match=old,available=available,corrected=identity[k]))
    x=pd.DataFrame(id_audit)
    for keys,name in [(["fund","snapshot"],"identity_by_snapshot"),(["currency"],"identity_by_currency")]:
        def agg(g):
            w=g.weight
            return pd.Series(dict(n=len(g),weight=float(w.sum()),available_weight=float(w[g.available].sum()),old_weight=float(w[g.old_match].sum()),corrected_weight=float(w[g.corrected].sum()),direct_weight=float(w[g.state.eq("EUR_DIRECT")].sum()),split_weight=float(w[g.state.eq("EUR_EXPLICIT_SPLIT")].sum())))
        x.groupby(keys).apply(agg,include_groups=False).reset_index().to_csv(out/(name+".csv"),index=False)
    x.groupby(["currency","state"]).agg(n=("state","size"),weight=("weight","sum")).reset_index().to_csv(out/"identity_reason.csv",index=False)
    audit=[]
    for row in p.itertuples():
        f=row.ticker[:-3]
        for lag in (7,63):
            r=dict(market="EU",ticker=row.ticker,date=row.date,known=row.known,lag=lag,status="NO_SNAPSHOT")
            hist=[d for d in snapshots.get(f,[]) if d<=row.known-pd.Timedelta(days=lag)]
            if not hist:audit.append(r);continue
            d=hist[-1];age=(row.known-d).days;r.update(snapshot=d,age=age)
            if age>200:r["status"]="STALE";audit.append(r);continue
            i=sessions.searchsorted(row.known-pd.Timedelta(days=1),side="right")-1
            if i<21:r["status"]="CALENDAR";audit.append(r);continue
            endpoints=[sessions[i-21],sessions[i-5],sessions[i]];g=groups[(f,d)]
            orig=g.w.sum();weights=[];rets=[];idw=0
            for q in g.itertuples():
                if not identity[(f,d,q.isin)]:continue
                idw+=q.w
                z=[eur(q.symbol,q.currency,k) for k in endpoints]
                v=np.array([k[0] for k in z]);ts=[k[1] for k in z]
                if not np.isfinite(v).all() or min(v)<=0 or not(ts[0]<ts[1]<ts[2]):continue
                weights.append(q.w);rets.append(np.diff(np.log(v)))
            cov=sum(weights)/orig;r.update(known_end=endpoints[-1],coverage=cov,identity_coverage=idw/orig,n_valid=len(weights),n_equity=len(g),hhi=float(((g.w/orig)**2).sum()))
            if cov<.8 or len(weights)<10:r["status"]="LOW_COVERAGE";audit.append(r);continue
            w=np.asarray(weights);w=w/w.sum();z=np.asarray(rets);r21=z.sum(axis=1);r5=z[:,1];r16=z[:,0]
            pp=w*np.maximum(r21,0);cc=float(((pp/pp.sum())**2).sum()-(w*w).sum()) if pp.sum()>0 else 0.
            r.update(status="OK",B21=float(w@(r21>0)),A=float(w@(r5>0)-w@(r16>0)),D21=float(np.sqrt(w@((r21-w@r21)**2))),C21=cc,B_equal=float(np.mean(r21>0)),A_equal=float(np.mean(r5>0)-np.mean(r16>0)))
            audit.append(r)
    pd.DataFrame(audit).to_csv(out/"weighted_plan_features.csv.gz",index=False)
    print("FEATURES",pd.DataFrame(audit).groupby(["lag","status"]).size().to_string(),flush=True)
    return identity

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("out",type=Path);p.add_argument("--stage",choices=["holdings","all"],default="all");a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
    assert isin_ok("DE000A0H08Q4") and not isin_ok("DE000A0H08Q5")
    h=collect(a.out)
    if a.stage=="all" and len(h):
        px,fx=prices(h,a.out)
        if px:compute(h,px,fx,a.out)
