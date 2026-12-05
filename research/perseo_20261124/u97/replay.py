"""Counterfactual orders using the frozen U96 model and U94/U91 monthly choices."""
import argparse
import warnings
from pathlib import Path
import numpy as np
import pandas as pd
from pausa import ROOT, EXCLUDE, PauseModel, pause_state, targets, update_gates
from fasi import BM,H,load_bars,PhaseModel,design,cluster_month,outcome
from allocazione import Ledger,Growth,candidates,target,expected_hold,EXPOSURE

CASES=((15,0),(30,0),(15,1))
METHODS=('base','canale','canale_ml')

def monthly_plans(market,names):
    df=pd.read_csv(ROOT/'u94/results/decisioni.csv.gz',parse_dates=['date'])
    method='ROSA_SECONDA' if market=='EU' else 'U91_MENSILE'
    lookup=pd.Index(names); out={}
    for row in df[(df.market==market)&(df.method==method)].itertuples():
        w=np.zeros(len(names))
        for ticker,weight in [(row.a,row.wa),(row.b,row.wb)]:
            if pd.notna(ticker) and weight>0:w[lookup.get_loc(ticker)]+=weight
        assert w.sum()<=1.00000001
        out[row.date]=w
    return out

def diagnostic(held,ids,w,xx,z,vol,recent,model):
    hold=expected_hold(held,z,vol,recent,model)
    cash=-.0015*held.sum()-.0001*(held>1e-8).sum()
    best=cash if held.sum()>.02 else np.nan
    identical=False
    if len(xx):
        delta=w[:,:,None]*EXPOSURE-held[None,ids,None]
        outside=held.copy();outside[ids]=0
        dist=np.abs(delta).sum(1)+outside.sum()
        scores=xx@model.beta-.0015*dist-.0001*((np.abs(delta)>1e-8).sum(1)+(outside>1e-8).sum())
        alternatives=scores[dist>.02]
        if len(alternatives):best=np.nanmax(np.r_[best,alternatives])
        identical=bool((dist<1e-8).any())
    return hold,best,cash,identical

def run(market,cache,out,end):
    dates,names,fam,o,h,l,c,v=load_bars(cache,market,end)
    n=len(names);bm=pd.Index(names).get_loc(BM[market])
    log=np.log(c);ret=np.diff(log,axis=0,prepend=np.full((1,n),np.nan))
    prev=np.roll(c,1,axis=0);tr=np.maximum.reduce([h-l,abs(h-prev),abs(l-prev)])/prev
    tr[0]=np.nan
    phase=PhaseModel(n);pause=PauseModel(n);growth=Growth()
    pending={}; probs=[];diags=[];intents=[];monthly=monthly_plans(market,names)
    active={m:np.ones(n,bool) for m in METHODS}
    ledgers={(b,m,p,k):Ledger(n,p/10000,k) for b in ('U96','coppie') for m in METHODS for p,k in CASES}
    lastmonth=None
    for t in range(127,len(dates)):
        day=dates[t];month=(day.year,day.month)
        stamp=t-H-1
        if stamp in pending:
            x,ok,vol,drop,dip,pause_mask,high,ids,w,xx,record=pending.pop(stamp)
            valid,y,_,terminal=outcome(o,stamp,vol,drop,dip)
            phase.add(x,y,valid&ok,dip,drop)
            pv,py,lab=targets(o,stamp,high,vol)
            pause.add(x,py,pause_mask&pv)
            if len(ids):
                missing=~np.isfinite(terminal[ids])
                complete=(np.tril(np.ones_like(w)) @ missing.astype(int))==0
                growth.add(xx,np.where(complete,w@np.nan_to_num(terminal[ids]),np.nan))
            if record:
                js,values=record
                ix=pv[js]
                if ix.any():
                    g=pd.DataFrame({'date':dates[stamp],'ticker':names[js[ix]],'evento':lab[js[ix]],'ret10':terminal[js[ix]]})
                    for method,a in values.items():
                        g[method+'_ripartenza']=a[ix,0]
                        g[method+'_cedimento']=a[ix,1]
                    probs.append(g)
        if month!=lastmonth:
            reps,groups,own=cluster_month(log,c,v,fam,t)
            phase.fit();pause.fit();growth.fit()
            counts=phase.count.copy();ng=growth.n
            lastmonth=month
        x,ok,vol,drop,dip=design(log,ret,tr,v,bm,t,reps,groups,own)
        vol=np.nan_to_num(vol,nan=.05); recent=ret[t-63:t]
        cond=pause_state(c,t,vol,dip)&ok
        eligible=cond&(counts>=24)&(pause.nfit>=12)
        pz=pause.predict(x,'personale')
        simple,ml=update_gates(c,t,active['canale'],active['canale_ml'],pz,eligible,pause.prior)
        now={'base':active['base'],'canale':simple,'canale_ml':ml}
        z=phase.predict(x,True);z[~ok,0]=0
        origin=(t-127)%H==0;test=day>=pd.Timestamp('2020-01-02')
        avail=reps[ok[reps]&(counts[reps]>=24)]
        ids,w,xx=candidates(z,vol,recent,avail,groups) if test or origin else ([],[],[])
        if origin:
            record=None
            if test:
                js=reps[eligible[reps]]
                vals={m:(pz if m=='personale' else pause.predict(x,m))[js,1:3].copy() for m in EXCLUDE}
                vals['storico']=pause.prior[js,:2].copy()
                record=js,vals
            pending[t]=(x,ok,vol,drop,dip,cond,np.max(c[t-21:t],axis=0),ids,w,xx,record)
        if test:
            shadow=ledgers['U96','base',15,0]
            held=shadow.weights()
            original=target(held,ids,w,xx,z,vol,recent,growth) if ng>=24 else None
            if ng>=24:
                hi=int(held.argmax());hold,best,cash,identical=diagnostic(held,ids,w,xx,z,vol,recent,growth)
                diags.append((day,names[hi] if held[hi]>0 else '',held[hi],hold,best,cash,identical,
                              original is None,float(z[hi,0]),bool(ok[hi]),len(avail)))
            for book,raw in [('U96',original),('coppie',monthly.get(day))]:
                # Take a snapshot before executing any order at this open.
                base=ledgers[book,'base',15,0]
                before=base.weights()
                desired=before if raw is None else raw
                for m in METHODS:
                    changed=now[m]!=active[m]
                    affects=changed & (desired>1e-8)
                    plan=None
                    if raw is not None or affects.any():
                        plan=desired*now[m]
                    if affects.any() and m!='base':
                        for j in np.flatnonzero(affects):
                            intents.append((day,book,m,names[j],bool(now[m][j]),desired[j],
                                            bool(simple[j]),bool(ml[j]),bool(eligible[j]),float(pz[j,0]),
                                            float(pz[j,1]),float(pz[j,2])))
                    for p,k in CASES:
                        a=ledgers[book,m,p,k]
                        a.open(t,o[t],plan,terminal=(t==len(dates)-1))
                        a.close(c[t])
        active=now
    dest=Path(out)/market;dest.mkdir(exist_ok=True,parents=True)
    pd.DataFrame(diags,columns='date prima quota mantenere alternativa cassa identico mantieni_previsto rendimento_ticker valido eleggibili'.split()).to_csv(dest/'diagnosi.csv.gz',index=False,float_format='%.10g')
    pd.DataFrame(intents,columns='date base metodo ticker attivo quota canale ml pausa_valida rendimento p_riparte p_cede'.split()).to_csv(dest/'transizioni.csv.gz',index=False,float_format='%.10g')
    pd.concat(probs,ignore_index=True).to_csv(dest/'previsioni.csv.gz',index=False,float_format='%.9g')
    nav=[];orders=[]
    for (book,m,p,k),account in ledgers.items():
        tab=pd.DataFrame(account.nav,columns=['t','nav','esposizione','n']);tab['date']=dates[tab.t]
        nav.append(tab.drop(columns='t').assign(base=book,metodo=m,pb=p,lag=k))
        tab=pd.DataFrame(account.orders,columns=['t','j','qty','prezzo','costo'])
        tab['date']=dates[tab.t.to_numpy(int)];tab['ticker']=names[tab.j.to_numpy(int)]
        orders.append(tab.drop(columns=['t','j']).assign(base=book,metodo=m,pb=p,lag=k))
    pd.concat(nav).to_csv(dest/'nav.csv.gz',index=False,float_format='%.12g')
    pd.concat(orders).to_csv(dest/'ordini.csv.gz',index=False,float_format='%.12g')
    print(market,dates[-1],len(diags),'sedute con fit',flush=True)

if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('market',choices=BM);a.add_argument('cache');a.add_argument('out');a.add_argument('--end',default='2026-11-02')
    args=a.parse_args()
    with warnings.catch_warnings():
        warnings.simplefilter('ignore',RuntimeWarning);run(args.market,args.cache,args.out,args.end)
