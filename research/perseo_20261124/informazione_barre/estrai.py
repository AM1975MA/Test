"""OHLCV osservabili alla chiusura nota e invarianti sul prefisso di storia."""
from pathlib import Path
import sys
import warnings
from zipfile import ZipFile
import numpy as np
import pandas as pd

HERE=Path(__file__).resolve().parent
PROJECT=HERE.parent
sys.path.insert(0,str(PROJECT/"spettro_momenti"))
from common import load_csv, save, WORK, CUT
from code_decile import labels
from episodi import market
OUT=HERE/"risultati"
OUT.mkdir(exist_ok=True)
PARENT=PROJECT/"spettro_momenti"/"risultati"
KEY=["market","date","ticker"]
BASE=["clv","vol_ratio","intra","gap","beta","resid_sd"]
NEW=["PRESSIONE","CONTINUITA","TENUTA"]
MODELS={"BASE":[],"PRESSIONE":[NEW[0]],"CONTINUITA":[NEW[1]],"TENUTA":[NEW[2]],"INSIEME":NEW}


def mean(x,nmin):
    return np.where(np.isfinite(x).sum(axis=0)>=nmin,np.nanmean(x,axis=0),np.nan)


def paired(a,b):
    valid=np.isfinite(a)&np.isfinite(b)
    return np.where(valid,a,np.nan),np.where(valid,b,np.nan),valid.sum(axis=0)


def one(op,hi,lo,cl,vol,bm):
    # All arrays end at the same known local close. Last column is the benchmark.
    assert cl.shape[0]==127
    with warnings.catch_warnings(),np.errstate(divide="ignore",invalid="ignore"):
        warnings.simplefilter("ignore",RuntimeWarning)
        h,l,c=hi[-21:],lo[-21:],cl[-21:]
        v=np.where(vol>0,vol,np.nan)
        clv=np.where((h>l)&(c>=l)&(c<=h),(2*c-l-h)/(h-l),np.nan)
        med=np.where(np.isfinite(v[-63:]).sum(axis=0)>=50,np.nanmedian(v[-63:],axis=0),np.nan)
        w=np.clip(v[-21:]/med,.25,4.)
        wc,weights,n=paired(clv,w)
        pressure=np.where(n>=17,np.nansum(wc*weights,axis=0)/np.nansum(weights,axis=0)-np.nanmean(wc,axis=0),np.nan)
        intra=np.log(cl/op)
        overnight=np.log(op[1:]/cl[:-1])
        intra-=intra[:,[bm]]
        overnight-=overnight[:,[bm]]
        x,y,n=paired(intra[-64:-1],overnight[-63:])
        x-=np.nanmean(x,axis=0);y-=np.nanmean(y,axis=0)
        denom=np.sqrt(np.nansum(x*x,axis=0)*np.nansum(y*y,axis=0))
        continuity=np.where((n>=50)&(denom>1e-14),np.nansum(x*y,axis=0)/denom,np.nan)
        returns=np.diff(np.log(cl),axis=0)
        b,r,n=paired(returns[:,[bm]],returns)
        dx=b-np.nanmean(b,axis=0); dy=r-np.nanmean(r,axis=0)
        ss=np.nansum(dx*dx,axis=0)
        beta=np.where((ss>1e-14)&(n>=100),np.nansum(dx*dy,axis=0)/ss,np.nan)
        eps=dy-dx*beta
        sd=np.nanstd(eps,axis=0)
        tail=b<=np.nanquantile(b,.2,axis=0)
        resilience=np.where((n>=100)&(sd>1e-10),mean(np.where(tail,eps,np.nan),15)/sd,np.nan)
        return dict(clv=mean(clv,17),vol_ratio=mean(v[-5:],4)/mean(v[-63:],50),
                    intra=mean(intra[-21:],17),gap=mean(overnight[-21:],17),beta=beta,resid_sd=sd,
                    PRESSIONE=pressure,CONTINUITA=continuity,TENUTA=resilience)


def extract(span):
    zpath=PROJECT/"previsione_sfida/probabilita_decili.zip"
    with ZipFile(zpath) as arc,arc.open("previsioni_decili_full.csv.gz") as f:
        panel=pd.read_csv(f,compression="gzip",parse_dates=["date","end"],float_precision="round_trip")
    output=[]
    for m,block in panel.groupby("market"):
        sig=load_csv(PARENT/f"segnali_momenti_{m}.csv").set_index("date")
        with np.load(WORK/"corrette"/f"{m}.npz") as f:
            dates=pd.DatetimeIndex(f["dates"])
            end=dates.searchsorted(CUT,side="right") if span=="prefix" else len(dates)
            dates=dates[:end]
            ids=pd.Index(f["names"])
            bars=[f[k][:end] for k in ("open","high","low","close","volume")]
        for date,g in block[block.date<=dates[-1]].groupby("date"):
            known=sig.at[date,"known"]
            assert known<date
            last=dates.get_loc(known)
            assert last>=126
            ix=ids.get_indexer(g.ticker)
            assert min(ix)>=0
            indices=np.r_[ix,ids.get_loc(market.BM[m])]
            sample=[data[last-126:last+1,indices] for data in bars]
            values=one(*sample,-1)
            rows=g[KEY+["end","upper","dir_upper"]].copy()
            rows["known"]=known
            for key,vals in values.items():
                rows[key+"_raw"]=vals[:-1]
                rows[key]=rows[key+"_raw"].rank(pct=True).sub(.5).fillna(0.)
            maturity=rows.end.iloc[0]
            rows["forward_return"]=np.nan
            if pd.notna(maturity) and maturity in dates:
                raw=bars[0][dates.get_loc(maturity),ix]/bars[0][dates.get_loc(date),ix]-1
                rows["forward_return"]=raw
                observed=np.isfinite(raw)
                if rows.upper.notna().any():
                    assert np.array_equal(rows.upper.notna(),observed)
                    np.testing.assert_allclose(rows.upper.to_numpy()[observed],labels(raw[observed],int(np.ceil(.1*sum(observed)))),atol=1e-12)
            else:
                rows[["end","upper"]]=[pd.NaT,np.nan]
            output.append(rows)
    out=pd.concat(output,ignore_index=True).sort_values(KEY).reset_index(drop=True)
    save(out,OUT/f"variabili_{span}.csv.gz")
    return out


if __name__=="__main__":
    full=extract("full")
    prefix=extract("prefix")
    cols=full.columns.difference(["end","upper","forward_return"])
    a=full[full.date<=CUT].reset_index(drop=True)
    pd.testing.assert_frame_equal(a[cols],prefix[cols])
    mask=prefix.end.notna()
    pd.testing.assert_frame_equal(prefix.loc[mask],a.loc[mask])
    print("Feature verificate sul prefisso",len(prefix))
