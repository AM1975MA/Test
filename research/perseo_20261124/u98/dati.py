"""Audit the archived inputs and construct causal weekly origins from a single market."""
from pathlib import Path
import sys
import argparse
import numpy as np
import pandas as pd

PROJECT=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(PROJECT/'u92'))
from bars import metadata

H=21
LAGS=(1,5,21,63)
ROOT=Path(__file__).resolve().parent

class History:
    def __init__(self,market,cache,end):
        with np.load(Path(cache)/(market+'.npz')) as bars:
            dates=pd.DatetimeIndex(bars['dates'])
            stop=dates.searchsorted(pd.Timestamp(end),side='right')
            self.dates=dates[:stop];self.tickers=pd.Index(bars['names'])
            self.close=bars['close'][:stop]
            self.volume=bars['volume'][:stop]
        assert self.dates.is_unique and self.dates.is_monotonic_increasing and self.tickers.is_unique
        assert np.all(self.close[np.isfinite(self.close)]>0)
        self.family=metadata(market).family.reindex(self.tickers).astype(str).to_numpy()
        self.log=np.log(self.close)
        self.weeks=np.flatnonzero(~self.dates.to_period('W-SUN').duplicated())
    def observe(self,t):
        window=self.log[t-63:t+1]
        ok=np.isfinite(window).all(0)
        raw=np.std(np.diff(window,axis=0),axis=0,ddof=1)
        scale=np.maximum(.002,raw)
        # A known zero-volatility history still has the preregistered floor.
        with np.errstate(invalid='ignore'):
            past=np.stack([(window[-1]-window[-h-1])/(scale*np.sqrt(h)) for h in LAGS],axis=1).clip(-4,4)
        ids=np.flatnonzero(ok)
        if len(ids):
            turnover=self.volume[t-62:t+1,ids]*self.close[t-62:t+1,ids]
            observed=np.isfinite(turnover).any(0)
            adv=np.full(len(ids),-np.inf)
            if observed.any():adv[observed]=np.nanmedian(turnover[:,observed],axis=0)
            ranked=pd.DataFrame({'j':ids,'ticker':self.tickers[ids],'family':self.family[ids],'adv':adv})
            ranked=ranked.sort_values(['family','adv','ticker'],ascending=[True,False,True]).drop_duplicates('family')
            ids=np.sort(ranked.j.to_numpy())
        return ok,scale,past,ids
    def future(self,t,scale):
        # Called only by the scorer or after this path has fully matured.
        path=self.log[t+1:t+H+1]-self.log[t]
        if len(path)!=H: raise ValueError('incomplete horizon')
        return (path/(scale[None,:]*np.sqrt(np.arange(1,H+1))[:,None])).T

def audit(cache,out):
    summary=[];holes=[];jumps=[];lines=[];cover=[]
    out.mkdir(exist_ok=True,parents=True)
    for m in ['EU','USA','TR']:
        hist=History(m,cache,'2026-11-02')
        d,c,n=hist.dates,hist.close,hist.tickers
        valid=np.isfinite(c);span=np.arange(len(d))[:,None]
        first=valid.argmax(0);last=len(d)-1-valid[::-1].argmax(0)
        inside=(span>=first)&(span<=last)&valid.any(0)
        recent=d>=pd.Timestamp('2020-01-02')
        ret=np.expm1(np.diff(hist.log,axis=0));large=np.isfinite(ret)&(abs(ret)>.25)
        for t,j in zip(*np.where(large)):
            jumps.append((m,d[t+1],n[j],c[t,j],c[t+1,j],ret[t,j]))
        for j,ticker in enumerate(n):
            seen=np.flatnonzero(valid[:,j])
            lines.append((m,ticker,hist.family[j],d[seen[0]] if len(seen) else pd.NaT,d[seen[-1]] if len(seen) else pd.NaT,
                          len(seen),np.sum(inside[:,j]&~valid[:,j]),np.sum(large[:,j])))
        for t in np.flatnonzero(recent & (inside.sum(1)>0) & (valid.sum(1)<inside.sum(1)*.5)):
            holes.append((m,d[t],valid[t].sum(),inside[t].sum()))
        summary.append((m,str(d.min().date()),str(d.max().date()),len(d),len(n),valid.any(0).sum(),len(set(hist.family)),
                        int((inside[recent]&~valid[recent]).sum()),int(inside[recent].sum()),int(large[recent[1:]].sum())))
        for t in hist.weeks:
            if t<63 or not recent[t]:continue
            ok,scale,_,representatives=hist.observe(t)
            good=np.isfinite(hist.future(t,scale)).all(1) if t+H<len(d) else np.zeros(len(n),bool)
            cover.append((m,d[t],d[t+H] if t+H<len(d) else pd.NaT,int(ok.sum()),len(representatives),int(good[representatives].sum())))
    tables=[('dati',summary,'mercato inizio fine sedute linee linee_con_prezzi famiglie_catalogo buchi_interni_2020 celle_attive_2020 salti_25_2020'),
            ('copertura_origini',cover,'mercato origine fine_orizzonte linee_64 famiglie_osservabili famiglie_valutabili'),
            ('date_con_buchi',holes,'mercato data linee_con_chiusura linee_tra_prima_e_ultima'),('salti_25',jumps,'mercato data ticker chiusura_precedente chiusura variazione'),
            ('qualita_ticker',lines,'mercato ticker famiglia prima ultima chiusure buchi_intermedi salti_25')]
    for name,data,cols in tables:pd.DataFrame(data,columns=cols.split()).to_csv(out/(name+'.csv'),index=False)
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('cache',type=Path);a.add_argument('out',type=Path)
    p=a.parse_args();audit(p.cache,p.out)
