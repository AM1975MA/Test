import json,time,hashlib,math
from pathlib import Path
import numpy as np
import pandas as pd
import requests,yfinance as yf
import acquire as a

OUT=Path('/tmp/h2-reconcile');OUT.mkdir(parents=True,exist_ok=True)
FUNDS=['EXV6','EXV4','EXV3','EXV5'];DATES=['2023-12-29','2025-12-30']
s=requests.Session();s.headers.update({"User-Agent":"Mozilla/5.0 (compatible; ETF source research)","Accept":"application/json, text/plain, */*"})
rows=[];hashes=[]
for f in FUNDS:
    for day in DATES:
        try:
            p=dict(portfolioId=a.FUNDS[f],portfolioType="ISHARES_FUND_DATA",appType="PRODUCT_PAGE",appSubType="ISHARES",targetSite="ishares-uk",locale="en_GB",userType="individual",component="holdings",asOfDate=day.replace("-",""))
            r=s.get(a.ENDPOINT,params=p,timeout=(8,15));r.raise_for_status()
            d=r.json()["componentsByNameMap"]["holdings"]["containersByNameMap"]["all"]["dataPointsByNameMap"]
            v={k:x.get("value") for k,x in d.items() if isinstance(x,dict)}
            assert str(v["asOfDate"])==day.replace("-","")
            cols=["ticker","exchange","isin","assetClass","holdingPercent","marketCurrencyCode","unitPrice","marketValue","unitsHeld"]
            z=pd.DataFrame({k:v[k] for k in cols});z["w"]=z.holdingPercent.map(a.number)
            for k in ("unitPrice","marketValue","unitsHeld"):z[k]=z[k].map(a.number)
            z=z[z.assetClass.astype(str).str.casefold().eq("equity")&z.w.gt(0)].copy()
            z["symbol"]=[a.symbol(str(t or ""),str(e or "")) for t,e in zip(z.ticker,z.exchange)]
            z["currency"]=z.marketCurrencyCode.astype(str).str.upper().replace({"GBX":"GBP"})
            z["fund"]=f;z["snapshot"]=pd.Timestamp(day);rows.append(z)
            hashes.append(dict(fund=f,date=day,sha256=hashlib.sha256(r.content).hexdigest(),n=len(z)))
        except Exception as e:
            hashes.append(dict(fund=f,date=day,error=repr(e)))
            if 'r' in locals() and r.status_code in (403,429):raise
        time.sleep(1.2)
pd.DataFrame(hashes).to_csv(OUT/'source_hashes.csv',index=False)
h=pd.concat(rows,ignore_index=True)
symbols=sorted(set(h.loc[h.symbol.ne(""),"symbol"]))
fx={c:"EUR"+c+"=X" for c in sorted(set(h.currency)) if c!="EUR" and len(c)==3}
tickers=symbols+list(fx.values());px={}
for i in range(0,len(tickers),32):
    ts=tickers[i:i+32]
    d=yf.download(ts,start="2023-12-27",end="2026-12-11",auto_adjust=False,actions=True,group_by="ticker",threads=4,progress=False,timeout=12)
    for t in ts:
        x=d[t] if isinstance(d.columns,pd.MultiIndex) and t in d.columns.get_level_values(0) else pd.DataFrame()
        if 'Close' in x:
            x=x.copy();x.index=pd.DatetimeIndex(x.index).tz_localize(None).normalize();px[t]=x
    time.sleep(1.2)
def close(t,day):
    q=px.get(t)
    if q is None or day not in q.index:return np.nan
    return float(q.loc[day,'Close'])
def factor(t,day):
    q=px.get(t)
    if q is None or 'Stock Splits' not in q:return np.nan
    v=q.loc[q.index>day,'Stock Splits'].dropna()
    return float(v[v.gt(0)].prod())
def ok(v):return bool(np.isfinite(v) and .95<=v<=1.05)
out=[]
for r in h.itertuples():
    day=r.snapshot;raw=close(r.symbol,day);split=factor(r.symbol,day);ex=1. if r.currency=='EUR' else close(fx.get(r.currency,''),day)
    old=raw/r.unitPrice if r.unitPrice>0 else np.nan
    # Yahoo London conventional pence for GBP listings; test base rule with this unit.
    scale=.01 if r.symbol.endswith('.L') and r.currency=='GBP' else 1.
    base=r.marketValue/r.unitsHeld if r.unitsHeld>0 else np.nan
    direct=raw*scale/r.unitPrice if r.unitPrice>0 else np.nan
    eur=raw*scale/ex/base if base>0 and ex>0 else np.nan
    eursplit=eur*split
    local_split=direct*split
    out.append(dict(fund=r.fund,date=str(day.date()),currency=r.currency,symbol=r.symbol,weight=r.w,has_quote=np.isfinite(raw),has_fx=np.isfinite(ex),split=split,
                    issuer_unit_to_base=r.unitPrice/base if base>0 else np.nan,
                    issuer_unit_to_local=r.unitPrice/(base*ex) if base>0 and ex>0 else np.nan,
                    old_match=ok(old) or (r.currency=='GBP' and (ok(old*100) or ok(old/100))),
                    local_match=ok(direct),local_split_match=ok(local_split),
                    eur_match=ok(eur),eur_split_match=ok(eursplit),
                    price_ratio_local=direct,price_ratio_eur=eur,price_ratio_eur_split=eursplit))
x=pd.DataFrame(out)
# Report aggregate weight ratios, plus compact de-identified price-basis diagnostics.
metrics=['has_quote','has_fx','old_match','local_match','local_split_match','eur_match','eur_split_match']
def summ(g):
    return pd.Series({**{k:float(g.weight[g[k]].sum()/g.weight.sum()) for k in metrics},'n':len(g),'weight':float(g.weight.sum()),'unit_to_base_median':g.issuer_unit_to_base.median(),'unit_to_local_median':g.issuer_unit_to_local.median()})
by=x.groupby(['fund','date']).apply(summ,include_groups=False).reset_index()
by.to_csv(OUT/'summary_fund.csv',index=False)
cc=x.groupby(['currency']).apply(summ,include_groups=False).reset_index();cc.to_csv(OUT/'summary_currency.csv',index=False)
x.drop(columns=['symbol','weight']).to_csv(OUT/'price_basis_ratios.csv.gz',index=False)
print('FUND',by.to_string(index=False),flush=True);print('CURRENCY',cc.to_string(index=False),flush=True)
