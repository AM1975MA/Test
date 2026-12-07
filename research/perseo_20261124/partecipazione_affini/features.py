"""Feature di partecipazione: grafo nativo, nessuna tassonomia ex-post."""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"direzione_affini"))
import affini as a
OUT=HERE/"risultati"
OUT.mkdir(exist_ok=True)
FEATURES=["breadth5","breadth_acc","residual21","coherence5","divergence5"]

def features(closes,tickers):
    _, peers, counts=a.graph(closes,tickers)
    _, z, own=a.moments(closes)
    ids={t:i for i,t in enumerate(tickers)}
    out={k:np.full(len(tickers),np.nan) for k in FEATURES}
    def daily_breadth(x):
        n=np.isfinite(x).sum(axis=1)
        return np.divide((x>0).sum(axis=1),n,out=np.full(len(x),np.nan),where=n>=3)
    for j,p in enumerate(peers):
        if counts[j]<3: continue
        x=z[:,[ids[t] for t in p.split("|")]]
        b=daily_breadth(x)
        if np.isfinite(b[-5:]).sum()<4 or np.isfinite(b[-21:-5]).sum()<13: continue
        n=np.isfinite(x).sum(axis=1)
        g=np.divide(np.nansum(x,axis=1),n,out=np.full(len(x),np.nan),where=n>=3)
        out["breadth5"][j]=np.nanmean(b[-5:])
        out["breadth_acc"][j]=np.nanmean(b[-5:])-np.nanmean(b[-21:-5])
        if np.isfinite(g[-21:]).sum()>=17: out["residual21"][j]=np.nanmean(g[-21:])
        out["coherence5"][j]=np.nanmean(np.abs(2*b[-5:]-1)*np.sign(b[-5:]-.5))
        if np.isfinite(z[-5:,j]).sum()>=4: out["divergence5"][j]=np.nanmean(z[-5:,j])-np.nanmean(g[-5:])
    return out

def extract(span):
    base=a.load_csv(a.INPUT/f"variabili_{span}.csv.gz")
    rows=[]
    for m,block in base.groupby("market"):
        with np.load(a.WORK/"corrette"/f"{m}.npz") as f:
            dates=pd.DatetimeIndex(f["dates"])
            end=dates.searchsorted(a.CUT,side="right") if span=="prefix" else len(dates)
            dates=dates[:end]; prices=f["close"][:end]; ids=pd.Index(f["names"])
        for date,data in block.groupby("date"):
            g=data.sort_values("ticker")
            known=g.known.unique()
            assert len(known)==1 and known[0]<date
            last=dates.get_loc(known[0]); assert last>=131
            tickers=g.ticker.tolist()
            assert len(set(tickers))==len(tickers)
            idx=ids.get_indexer(tickers+[a.market.BM[m]])
            assert idx.min()>=0
            values=features(prices[last-131:last+1,idx],tickers)
            row=g[a.KEY+["known"]].copy()
            for k,v in values.items():
                row[k+"_raw"]=v
                row[k]=row[k+"_raw"].rank(pct=True).sub(.5).fillna(0.)
            rows.append(row)
    result=pd.concat(rows,ignore_index=True).sort_values(a.KEY).reset_index(drop=True)
    a.save(result,OUT/f"variabili_{span}.csv.gz")
    return result

if __name__=="__main__":
    full,prefix=extract("full"),extract("prefix")
    pd.testing.assert_frame_equal(full.loc[full.date<=a.CUT].reset_index(drop=True),prefix)
    print("Prefix parity OK",len(full),len(prefix))
