"""Registro completo TR Italia e normalizzazione dell'esposizione prima di ogni campione."""
import argparse
import gzip
import json
import re
import unicodedata
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pandas as pd

from collect import parse_catalog

HERE=Path(__file__).resolve().parent
FX=r"USD|EUR|GBP|CHF|JPY|CAD|AUD|SEK|NOK|PLN|CZK|BRL|CNY|MXN|SGD|HKD|NZD"


def clean(s):
    s=unicodedata.normalize("NFKD",str(s).replace("®","").replace("™","")).encode("ascii","ignore").decode()
    return re.sub(r"[^a-z0-9]+"," ",s.casefold()).strip()


def identity(row):
    broker=str(row["broker_name"])
    if re.search(r"\b(?:[1-9](?:[.,]\d+)?x|x[2-9]|leveraged|inverse|lev)\b",broker,re.I):
        return "","","LEVA_INVERSO"
    index=str(row["index"] or "").strip()
    if not index or pd.isna(row["index"]) or clean(index) in ("na","other","active","none","basket"):
        return "","","INDICE_NON_VERIFICATO"
    if pd.isna(row["hedged"]):
        return "","","COPERTURA_NON_VERIFICATA"
    idx=clean(index)
    label=" ".join([index,str(row["product_name"]),str(row["broker_name"])])
    if row["strategies"]=="Short & Leveraged" or re.search(r'\b(leveraged|inverse|[-+]?\d+x|[-+]?x\d+)\b',label,re.I):
        return "","","LEVA_INVERSO"
    if row["xetra_status"].startswith(("DOCUMENTED_PRODUCT_EXCLUSION","LEVERAGED_OR_INVERSE_LABEL","DATA_SOURCE_QUARANTINE")):
        return "","","ESCLUSIONE_OLC108"
    if re.search(r"\b(bitcoin|ether(eum)?|crypto(currency)?|solana|cardano|polkadot|avalanche|chainlink|ripple|dogecoin)\b",index,re.I) and not re.search(r"\b(equity|industry|companies|innovators)\b",index,re.I):
        return "","","CRYPTO"
    hedge="APERTO"
    if row["hedged"]:
        # Hedge currency is the target of an explicit hedge; trading or fund currency alone is not evidence.
        m=re.search(r"\b("+FX+r")\s*(?:(?:daily|monthly|currency)\s+)?hedg",label,re.I) or re.search(r"hedged\s+(?:to\s+)?("+FX+r")\b",label,re.I)
        if not m:return "","","VALUTA_HEDGE_DA_VERIFICARE"
        hedge=m[1].upper()
        idx=re.sub(r"\b"+hedge.lower()+r"\s+(?:(?:daily|monthly|currency)\s+)?hedged\b","",idx)
    # Net/gross equity calculation variants can be reconciled only via a verified alias.
    # The source supplies a standardised index name across share classes; do not strip strategy modifiers.
    idx=" ".join(idx.split())
    idx=re.sub(r"\bs p\s*(?=\d)","s p ",idx)
    if idx.startswith("msfx"):
        # Opposite quote conventions for the very same long/short currency pair count once.
        b=broker.upper().replace("EURO","EUR")
        long=re.search(r"\bLONG\s+("+FX+r")\b",b)
        short=re.search(r"\bSHORT\s+("+FX+r")\b",b)
        if long and short:
            idx="fx long "+long[1].lower()+" short "+short[1].lower()
    if re.search(r"\bbuffer(?:ed)?\b|defined outcome",str(row["product_name"]),re.I):
        month_names=["January","February","March","April","May","June","July","August","September","October","November","December"]
        text=clean(row["product_name"])
        terms=[name[:3].lower() for name in month_names if re.search(r"\b(?:"+name.lower()+"|"+name[:3].lower()+r")\b",text)]
        if terms:
            idx+=" "+" ".join(terms)
    family=idx+" | "+hedge
    return family,hedge,"AMMISSIBILE"


def registry(work,inputs):
    cat=parse_catalog((work/"tr_it.txt").read_text())
    assert cat['isin'].is_unique
    ref=pd.read_csv(work/"etfdb_basic.csv")
    assert ref['isin'].is_unique
    cat=cat.merge(ref[["isin","name","index","hedged","inception_date","currency","strategies"]].rename(columns={"name":"product_name"}),on="isin",how="left")
    cat["meta_source"]=np.where(cat["index"].notna(),"etfdb_2026-10-24","")
    for idx,r in cat[cat["index"].isna()].iterrows():
        p=work/"u64_cache"/"metadata"/(r["isin"]+".json.gz")
        if not p.exists():continue
        d=json.load(gzip.open(p,"rt"))
        if "index" not in d:continue
        hedge=d["hedge_label"].strip().lower()
        flag=False if hedge in ("no","unhedged") else (True if "hedg" in hedge or hedge=="yes" else np.nan)
        cat.loc[idx,["product_name","index","hedged","currency","meta_source"]]=[d["name"],d["index"],flag,d["currency"],"justETF_profilo"]
        if d["inception"]:
            cat.loc[idx,"inception_date"]=pd.to_datetime(d["inception"],dayfirst=True).strftime("%Y-%m-%d")
    evidence=pd.read_csv(HERE/"FONTI_INDICI.csv",keep_default_na=False).set_index("isin")
    for idx,r in cat[cat["index"].isna()&cat["isin"].isin(evidence.index)].iterrows():
        a=evidence.loc[r["isin"]]
        cat.loc[idx,["product_name","index","hedged","meta_source","strategies"]]=[
            a["name"],a["canonical_index"],bool(a["hedge"]),"documento_specifico","Short & Leveraged" if a["inverse"] else "Long-only"]
    with ZipFile(next(inputs.rglob("OLC108*.zip"))) as z:
        cov=pd.read_csv(z.open("OLC108/data/UNIVERSE_COVERAGE.csv"))
    cat=cat.merge(cov[["isin","symbol","admitted","universe_status","listing_first_date"]],on="isin",how="left")
    cat.rename(columns={"universe_status":"xetra_status"},inplace=True)
    cat["xetra_status"]=cat.xetra_status.fillna("FUORI_PANNELLO")
    # Archived market status may contain commentary; retain its primary category in the registry.
    cat["xetra_status"]=cat.xetra_status.str.split(":").str[0]
    cat["xetra_vetted"]=cat.admitted.eq(True)
    cat[["family","hedge","status"]]=pd.DataFrame([identity(r) for _,r in cat.iterrows()],index=cat.index)
    old=pd.read_csv(work/"review_src/u19_raw/data/TR1846_CLASSIFICATION.csv")
    cat["nel_vecchio_TR1846"]=cat["isin"].isin(old["isin"])
    return cat.drop(columns="admitted")


def build_prices(cat,work,inputs):
    vetted=cat[cat.xetra_vetted&cat.status.eq("AMMISSIBILE")]
    with ZipFile(next(inputs.rglob("OLC108*.zip"))) as z:
        def bars(symbol):
            return pd.read_csv(z.open("OLC108/data/prices/"+symbol+".csv.gz"),compression="gzip",parse_dates=["date"]).set_index("date")
        bench=bars("SXR8.DE")
        dates=bench.loc["2018":"2026-11-13"].index
        dates=dates[dates.dayofweek<5]
        excluded=pd.DataFrame(json.loads(z.read("OLC108/data/SOURCE_BAR_QUARANTINE.json")))
        flagged={k:pd.DatetimeIndex(v.date) for k,v in excluded.groupby("isin")}
        values={}
        validations=[]
        for r in vetted.itertuples():
            f=bars(r.symbol).reindex(dates)
            good=f.observed.eq(True)&f.volume.gt(0)&f.adj_close.gt(0)
            if pd.notna(r.listing_first_date):good &= dates>=pd.Timestamp(r.listing_first_date)
            if r.isin in flagged:good &= ~dates.isin(flagged[r.isin])
            values[r.isin]=f.adj_close.where(good).to_numpy()
            if r.isin in ("IE00B5BMR087","IE0031442068","IE00B3XXRP09","IE00BMC38736","IE00B6YX5C33","IE00B53SZB19"):
                alt=read_chart(work,r.isin,dates)
                if alt is not None:
                    both=pd.DataFrame({"x":values[r.isin],"y":alt},index=dates).dropna()
                    daily=np.log(both).diff().dropna()
                    validations.append(dict(isin=r.isin,n=len(both),start=both.index[0],end=both.index[-1],corr=daily.x.corr(daily.y),
                        x_return=both.x.iloc[-1]/both.x.iloc[0]-1,chart_return=both.y.iloc[-1]/both.y.iloc[0]-1))
    cat["price_source"]=""
    cat.loc[cat["isin"].isin(values),"price_source"]="XETRA_OLC108"
    for r in cat[~cat.xetra_vetted&cat.status.eq("AMMISSIBILE")].itertuples():
        vals=read_chart(work,r.isin,dates)
        if vals is not None:
            values[r.isin]=vals
            cat.loc[cat["isin"].eq(r.isin),"price_source"]="JUSTETF_EUR"
    prices=pd.DataFrame(values,index=dates)
    for r in cat[cat.price_source.ne("")].itertuples():
        if pd.notna(r.inception_date):prices.loc[prices.index<pd.Timestamp(r.inception_date),r.isin]=np.nan
    cat["first_price"]=cat["isin"].map(prices.apply(pd.Series.first_valid_index))
    cat["last_price"]=cat["isin"].map(prices.apply(pd.Series.last_valid_index))
    cat["price_days"]=cat["isin"].map(prices.count()).fillna(0).astype(int)
    return cat,prices,pd.DataFrame(validations)


def read_chart(work,isin,dates):
    p=work/"u64_cache"/"charts"/(isin+".json.gz")
    if not p.exists():return None
    d=json.load(gzip.open(p,"rt"))
    if not d.get("series"):return None
    df=pd.DataFrame(d["series"],columns=["date","v"])
    idx=pd.to_datetime(df.date)
    if not idx.is_unique or not idx.is_monotonic_increasing:return None
    s=pd.Series(df.v.to_numpy(dtype=float),index=idx).reindex(dates)
    return s.where(s.gt(0)).to_numpy() if s.gt(0).any() else None


def main():
    p=argparse.ArgumentParser()
    p.add_argument("--work",type=Path,required=True)
    p.add_argument("--inputs",type=Path,required=True)
    a=p.parse_args()
    cat,prices,val=build_prices(registry(a.work,a.inputs),a.work,a.inputs)
    out=HERE/"results"
    cat.to_csv(out/"CATALOGO_TR.csv",index=False)
    val.to_csv(out/"CONFRONTO_FONTI.csv",index=False)
    np.savez_compressed(a.work/"u64_cache"/"prices.npz",dates=prices.index.to_numpy(),names=prices.columns.to_numpy(dtype=str),close=prices.to_numpy())
    print(len(cat),len(prices.columns),cat.family.replace("",np.nan).nunique(),len(prices))


if __name__=="__main__":
    main()
