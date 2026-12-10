"""H3-E stock model. Frozen protocol; no ETF labels used in stock fit."""
import argparse, hashlib, math
from pathlib import Path
import numpy as np
import pandas as pd
import exchange_calendars as xc
import acquire_h3 as a

C=["r5","r21","r63","r126","volratio"]
H=[5,21,63,126]
def fit_panel(p):
    p=p.sort_values(["date","isin"]).copy()
    p["month"]=p.date.dt.to_period("M")
    assert not p.duplicated(["date","isin"]).any()
    pred=[];coefs=[]
    for month,cur in p.groupby("month",sort=True):
        tr=p[p.maturity.lt(month.start_time)&p.y.notna()]
        if tr.month.nunique()<12:continue
        X=tr[C].to_numpy();y=tr.y.to_numpy()
        w=(1/tr.groupby("month").isin.transform("size")).to_numpy()
        b=np.linalg.solve(np.eye(len(C))+X.T@(w[:,None]*X),X.T@(w*y))
        z=cur.copy();z["score"]=cur[C].to_numpy()@b;pred.append(z)
        coefs.append(dict(month=str(month),n_train=len(tr),n_months=int(tr.month.nunique()),latest_maturity=str(tr.maturity.max().date()),**dict(zip(C,b))))
    return (pd.concat(pred,ignore_index=True) if pred else pd.DataFrame()),pd.DataFrame(coefs)

def get_panel(h,px,fx,identity,p,lag):
    cal=xc.get_calendar("XETR",start="2022-01-01",end="2026-11-03")
    sess=pd.DatetimeIndex(cal.sessions).tz_localize(None)
    # Exact daily closes only, no holiday forward fill; use preceding available FX
    # close for open returns with at most three calendar days staleness.
    fxclose={c:px[t].Close.reindex(sess) for c,t in fx.items() if t in px}
    fxopen={}
    for c,t in fx.items():
        if t not in px:continue
        z=px[t].Close.dropna();pos=z.index.searchsorted(sess,side="left")-1
        good=pos>=0;v=np.full(len(sess),np.nan);q=np.flatnonzero(good)
        if len(q):
            elapsed=(sess[q]-z.index[pos[q]]).days
            use=q[elapsed<=3];v[use]=z.iloc[pos[use]].to_numpy()
        fxopen[c]=pd.Series(v,index=sess)
    series={}
    def series_for(t,c):
        if (t,c) in series:return series[t,c]
        if t not in px:return None
        z=px[t].reindex(sess)
        if not {"Open","Close","Adj Close"}<=set(z):return None
        close=z["Adj Close"];op=z.Open*z["Adj Close"]/z.Close
        if c!="EUR":
            if c not in fxclose or c not in fxopen:return None
            close=close/fxclose[c];op=op/fxopen[c]
        if c=="GBP" and t.endswith(".L"):close=close/100;op=op/100
        ret=np.log(close.where(close>0)).diff().to_numpy()
        o=np.log(op.where(op>0)).to_numpy()
        series[t,c]=(ret,o)
        return series[t,c]
    bm=series_for("EXSA.DE","EUR")
    if bm is None:raise RuntimeError("benchmark missing")
    br,bo=bm
    h=h.copy();h["snapshot"]=pd.to_datetime(h.snapshot)
    groups={(f,d):g for (f,d),g in h.groupby(["fund","snapshot"])}
    snapshots={f:sorted(g.snapshot.unique()) for f,g in h.groupby("fund")}
    memberships=[];allplan=[];stock=[];conflicts=0
    for date,cur in p.groupby("date",sort=True):
        assert cur.known.nunique()==1
        known=cur.known.iloc[0];j=sess.searchsorted(known-pd.Timedelta(days=1),side="right")-1
        k=sess.searchsorted(date)
        k2=k+21
        end=sess[k2] if k2<len(sess) and sess[k]==date else pd.NaT
        candidates={}
        for q in cur.itertuples():
            f=q.ticker[:-3];hist=[d for d in snapshots.get(f,[]) if d<=known-pd.Timedelta(days=lag)]
            plan=dict(market="EU",ticker=q.ticker,date=date,known=known,lag=lag,status="NO_SNAPSHOT")
            if not hist:allplan.append(plan);continue
            d=hist[-1];age=(known-d).days;plan.update(snapshot=d,age=age)
            if age>200:plan["status"]="STALE";allplan.append(plan);continue
            g=groups[f,d];orig=g.w.sum()
            plan.update(status="PENDING",n_equity=len(g),hhi=float(((g.w/orig)**2).sum()),orig_weight=float(orig),known_end=sess[j])
            allplan.append(plan)
            for z in g.itertuples():
                if not identity.get((f,d,z.isin),False):continue
                if not z.symbol:continue
                candidates.setdefault(z.isin,set()).add((z.symbol,z.currency))
                memberships.append(dict(ticker=q.ticker,date=date,known=known,isin=z.isin,weight=float(z.w)))
        for isin,pairs in sorted(candidates.items()):
            if len(pairs)!=1:conflicts+=1;continue
            t,c=next(iter(pairs));ser=series_for(t,c)
            if ser is None or j<126:continue
            r,o=ser;u=r[j-125:j+1];v=br[j-125:j+1];ok=np.isfinite(u)&np.isfinite(v)
            if ok.sum()<100 or not ok[-1]:continue
            b0=v[ok]-v[ok].mean();den=b0@b0
            if den<1e-12:continue
            beta=float(b0@(u[ok]-u[ok].mean())/den)
            z=u-beta*v;sigma=max(.003,float(np.std(z[ok],ddof=1)))
            feat=[]
            for n in H:
                v1=z[-n:];good=np.isfinite(v1)
                if good.sum()<math.ceil(.8*n):break
                feat.append(float(np.clip(v1[good].sum()/(sigma*np.sqrt(good.sum())),-5,5)))
            if len(feat)!=4:continue
            s5=np.nanstd(z[-5:],ddof=1);s63=np.nanstd(z[-63:],ddof=1)
            vol=float(np.clip(np.log(max(s5,1e-8)/max(s63,1e-8)),-3,3))
            target=np.nan
            if pd.notna(end) and np.isfinite([o[k],o[k2],bo[k],bo[k2]]).all():
                target=(o[k2]-o[k]-beta*(bo[k2]-bo[k]))/(sigma*np.sqrt(21))
            stock.append(dict(date=date,known=known,isin=isin,beta=beta,sigma=sigma,maturity=end,y=target,**dict(zip(C,feat+[vol]))))
    return pd.DataFrame(stock),pd.DataFrame(memberships),pd.DataFrame(allplan),conflicts

def eval_stock(pred,lag,out):
    if pred.empty:return
    q=pred[pred.y.notna()].copy();q["l0"]=q.y**2;q["l1"]=(q.y-q.score)**2
    z=q.groupby("date").agg(n=("isin","size"),zero=("l0","mean"),model=("l1","mean")).reset_index()
    z["rank_ic"]=[g.y.corr(g.score,method="spearman") for _,g in q.groupby("date")]
    z["lag"]=lag;z.to_csv(out/("stock_losses_"+str(lag)+".csv"),index=False)
    print("STOCK_TEST",lag,"predictions",len(pred),"mature",len(q),"dates",len(z),"zero",z.zero.mean(),"model",z.model.mean(),flush=True)

def aggregate(pred,mem,plans,lag):
    res=[]
    if not pred.empty:
        m=mem.merge(pred,on=["date","known","isin"],how="inner",validate="many_to_one")
        m["rhat"]=m.score*m.sigma*np.sqrt(21)
        for c in C:m["agg_"+c]=m[c]*m.sigma
        gg={(t,d):g for (t,d),g in m.groupby(["ticker","date"])}
    else:gg={}
    for z in plans.to_dict("records"):
        if z["status"]!="PENDING":res.append(z);continue
        g=gg.get((z["ticker"],z["date"]))
        if g is None or not len(g):z["status"]="NO_STOCK_FORECAST";res.append(z);continue
        w=g.weight.to_numpy();cov=float(w.sum()/z["orig_weight"]);z.update(coverage=cov,n_valid=len(g))
        if cov<.8 or g["isin"].nunique()<10:z["status"]="LOW_COVERAGE";res.append(z);continue
        w=w/w.sum();z.update(status="OK",bottomup=float(w@g.rhat),bottomup_equal=float(g.rhat.mean()))
        for c in C:z["agg_"+c]=float(w@g["agg_"+c])
        res.append(z)
    return pd.DataFrame(res)

def run(out):
    out.mkdir(parents=True,exist_ok=True)
    h=a.collect(out)
    s=pd.read_csv(out/"snapshot_audit.csv").sort_values(["fund","requested"])
    dig=hashlib.sha256("".join(f"{r.fund}|{r.requested}|{r.sha256}\n" for r in s.itertuples()).encode()).hexdigest()
    print("SOURCE_HASH",dig,flush=True)
    assert dig=="a27cd0b89e0ed9821fa46bbe979f929fdf879fef222ed5efcfa269d80520d455","source revision or incomplete acquisition"
    px,fx=a.prices(h,out);assert px
    identity=a.compute(h,px,fx,out)
    p=pd.read_csv(a.PROJECT/"direzione_affini/risultati/previsioni_full.csv.gz",parse_dates=["date","known"])
    p=p[p.market.eq("EU")&p.ticker.isin([f+".DE" for f in a.FUNDS])&p.known.ge("2023-01-01")]
    allout=[];audits=[]
    for lag in (7,63):
        stock,mem,plans,conflicts=get_panel(h,px,fx,identity,p,lag)
        assert not stock.duplicated(["date","isin"]).any()
        print("STOCK_PANEL",lag,len(stock),"dates",stock.date.nunique(),"conflicts",conflicts,flush=True)
        pred,coef=fit_panel(stock);coef.to_csv(out/f"stock_coefficients_{lag}.csv",index=False)
        eval_stock(pred,lag,out)
        for cut in pd.to_datetime(["2025-06-30","2026-01-30"]):
            sub=stock[stock.date<=cut].copy();sub.loc[sub.maturity>cut,"y"]=np.nan
            short,_=fit_panel(sub)
            if not short.empty:
                full=pred[pred.date<=cut].sort_values(["date","isin"])
                short=short.sort_values(["date","isin"])
                pd.testing.assert_frame_equal(full[["date","isin","score"]].reset_index(drop=True),short[["date","isin","score"]].reset_index(drop=True),atol=1e-12,rtol=1e-12)
                audits.append(dict(lag=lag,cut=str(cut.date()),rows=len(short),status="PASS"))
        stock.groupby("date").agg(n=("isin","size"),mature=("y","count")).reset_index().to_csv(out/f"stock_panel_counts_{lag}.csv",index=False)
        agg=aggregate(pred,mem,plans,lag);allout.append(agg)
        print("BOTTOMUP",lag,agg.groupby("status").size().to_string(),flush=True)
    pd.concat(allout,ignore_index=True).to_csv(out/"bottomup_plan_features.csv.gz",index=False)
    pd.DataFrame(audits).to_csv(out/"stock_prefix_audit.csv",index=False)

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("out",type=Path);args=p.parse_args();run(args.out)
