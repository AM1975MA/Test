"""Reweight only a parent's actually held pair on its own trade calendar."""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
from analisi import HERE,SPECS,account,performance,monthly


def balance(value, holdings, prices, weights, rate, estimated_fee):
    before=holdings*prices
    net=value-estimated_fee
    for _ in range(50):
        target=weights*net
        delta=target-before
        active=abs(delta)>1e-10*value
        cost=active.sum()+abs(delta[active]).sum()*rate
        if abs(value-cost-net)<1e-8:
            deltas=np.where(active,delta,0.)
            return holdings+deltas/prices,value-before.sum()-deltas.sum()-cost,deltas,cost
        net=value-cost
    raise RuntimeError("Failure to settle")

def simulate(root, signal, market, raw, fee, direction):
    nav=account(root,fee)
    trades=pd.read_csv(root/"ORDINI.csv.gz",parse_dates=["date"]).query('method=="U76" and bps==@fee')
    names=pd.Index(sorted(set(trades.ticker)))
    with np.load(raw/"work76"/f"{market}_quotes.npz") as z:
        ids=pd.Index(z["names"]).get_indexer(names);dates=pd.DatetimeIndex(z["dates"])
        assert min(ids)>=0
        op=pd.DataFrame(z["O"][:,ids],index=dates)
        close=pd.DataFrame(z["C"][:,ids],index=dates)
        prices=op.fillna(close.ffill().shift()).fillna(1.).loc[nav.index].to_numpy()
        obs=op.loc[nav.index].notna().to_numpy()
    source=np.zeros(len(names));own=source.copy();sc=oc=10000.
    events={d:h for d,h in trades.groupby("date",sort=False)}
    calendar=signal.set_index("day").to_dict("index");pair=None
    ledger=[];actual=[];holdout=[];worst=0.
    for k,(date,reported) in enumerate(nav.items()):
        px=prices[k]; start=oc+own@px
        assert abs(sc+source@px-reported)<.0001
        worst=max(worst,abs(start-reported))
        ledger.append(start)
        if date in calendar:
            s=calendar[date]
            pair=(names.get_indexer([s["a"],s["b"]]), np.sign(s["TOTALE"]))
        if date not in events:continue
        daily=events[date]
        opened=daily[daily.kind=="rebalance"]
        if len(opened):
            for r in opened.itertuples():
                j=names.get_loc(r.ticker)
                source[j]+=r.notional/px[j];sc-=r.notional+r.cost
            source[abs(source*px)<1e-7]=0.
            weights=source*px/(sc+source@px)
            (a,b),sign=pair
            if direction and a>=0 and b>=0 and a!=b and min(weights[a],weights[b])>1e-9 and sign:
                share=weights[[a,b]].copy()
                tilted=share*np.array([1+direction*sign/3,1-direction*sign/3])
                weights[[a,b]]=share.sum()*tilted/tilted.sum()
                holdout.append(date)
            own,oc,d,cost=balance(start,own,px,weights,fee/10000,opened.cost.sum()*start/reported)
            if not direction and abs(cost-opened.cost.sum())>.01:
                raise ArithmeticError((market,date,cost,opened.cost.sum(),d[d!=0],opened.notional.tolist()))
            for j in np.flatnonzero(d):
                assert obs[k,j]
                actual.append((date,names[j],d[j],px[j],1+abs(d[j])*fee/10000))
        for r in daily[daily.kind=="stop"].itertuples():
            j=names.get_loc(r.ticker)
            fraction=-r.units/source[j]
            assert -1e-9<=fraction<=1+1e-7
            source[j]+=r.units;sc-=r.notional+r.cost
            if own[j]*r.price_adjusted<1e-7:continue
            u=min(1.,fraction)*own[j];v=-u*r.price_adjusted;c=1+abs(v)*fee/10000
            own[j]-=u;oc-=v+c
            actual.append((date,names[j],v,r.price_adjusted,c))
        assert oc>=-1e-5 and (own*px>=-1e-5).all()
    if not direction:assert worst<.001,(market,fee,worst)
    return pd.Series(ledger,index=nav.index),actual,len(holdout),worst


def main(work,raw,dest):
    stats=[];allorders=[];allnav=[]
    for parent,market in SPECS:
        root=HERE.parent/"u76/results"/market if parent=="U76" else raw/"work78/accounts/COMPACT125"/market
        sig=pd.read_csv(work/"full"/parent/"TOTALE"/market/"SEGNALI.csv",parse_dates=["day"])
        for fee in (15,30):
            b=account(root,fee)
            for d,mode in ((0,"PARITA"),(1,"TOTALE"),(-1,"INVERSO")):
                s,orders,interventions,error=simulate(root,sig,market,raw,fee,d)
                c,dd=performance(s)
                stats.append(dict(parent=parent,market=market,bps=fee,mode=mode,cagr=c,maxdd=dd,
                                  delta=c-performance(b)[0],reweights=interventions,orders=len(orders),parity_error=error if d==0 else np.nan))
                h=pd.DataFrame(orders,columns=["date","ticker","notional","price","cost"])
                allorders.append(h.assign(parent=parent,market=market,bps=fee,mode=mode))
                allnav.append(s.rename("nav").rename_axis("date").reset_index().assign(parent=parent,market=market,bps=fee,mode=mode))
    pd.DataFrame(stats).to_csv(dest/"CALENDARIO_FISSO.csv",index=False)
    for tables,name in ((allnav,"NAV_FISSO"),(allorders,"ORDINI_FISSI")):
        pd.concat(tables,ignore_index=True).to_csv(dest/(name+".csv.gz"),index=False,compression={"method":"gzip","mtime":0})

if __name__=="__main__":
    p=argparse.ArgumentParser()
    for arg in ("work","raw","dest"):p.add_argument(arg,type=Path)
    a=p.parse_args();main(a.work,a.raw,a.dest)
