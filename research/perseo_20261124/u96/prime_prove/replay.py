"""Run one market. All decisions precede the open used for execution."""
import argparse
from pathlib import Path
import warnings
import numpy as np
import pandas as pd
from fasi import BM, H, PROJECT, PhaseModel, cluster_month, design, load_bars, outcome
from allocazione import Growth, Ledger, candidates, target

def run(cache, destination, market, end):
    dates,names,families,o,h,l,c,v=load_bars(cache,market,end)
    bm=pd.Index(names).get_loc(BM[market]); n=len(names)
    log=np.log(c);ret=np.diff(log,axis=0,prepend=np.full((1,n),np.nan))
    prev=np.roll(c,1,axis=0)
    tr=np.maximum.reduce([h-l,abs(h-prev),abs(l-prev)])/prev
    tr[0]=np.nan
    phase=PhaseModel(n)
    models={mode:Growth() for mode in ('personale','comune')}
    accounts={(mode,cost,lag):Ledger(n,cost/10000,lag) for mode in models for cost,lag in [(15,0),(30,0),(15,1)]}
    pending={}; evaluation=[]; fits=[]; decision_log=[]
    month=None
    for t in range(127,len(dates)):
        day=dates[t]; key=(day.year,day.month)
        # Ten forward opens following the entry plus one day of publication lag.
        stamp=t-H-1
        if stamp in pending:
            px,mask,vol0,drop0,dip0,preds,priors,pf=pending.pop(stamp)
            valid,y,labels,terminal=outcome(o,stamp,vol0,drop0,dip0)
            phase.add(px,y,valid&mask,dip0,drop0)
            for mode,(ids,weights,xx) in pf.items():
                if len(ids):
                    clean=np.isfinite(terminal[ids])
                    obs=(np.tril(np.ones_like(weights)) @ (~clean).astype(int))==0
                    drift=weights @ np.nan_to_num(terminal[ids])
                    models[mode].add(xx,np.where(obs,drift,np.nan))
            if dates[stamp]>=pd.Timestamp('2020-01-02') and len(preds):
                js,pers,common,reduced,cond_dip,cond_drop=preds
                good=valid[js]
                if good.any():
                    ids=js[good]
                    frame=pd.DataFrame({'date':dates[stamp],'ticker':names[ids],'esito':labels[ids],
                                        'flessione':dip0[ids],'cedimento_precedente':drop0[ids],'ret10':terminal[ids]})
                    for prefix,arr in [('p',pers[good]),('c',common[good]),('b',priors[good]),('r',reduced[good]),('d',cond_dip[good]),('v',cond_drop[good])]:
                        for j in range(arr.shape[1]):frame[prefix+str(j)]=arr[:,j]
                    evaluation.append(frame)
        if key!=month:
            reps,groups,own=cluster_month(log,c,v,families,t)
            phase.fit();nfit=phase.count.copy()
            base=phase.rhs[:,0,1:]/np.maximum(1,nfit[:,None])
            for model in models.values():model.fit()
            growth_counts={m:mod.n for m,mod in models.items()}
            fits.append((day,int((nfit>=24).sum()),len(reps),growth_counts['personale'],growth_counts['comune']))
            month=key
        x,ok,vol,drop,dip=design(log,ret,tr,v,bm,t,reps,groups,own)
        vol=np.nan_to_num(vol,nan=.05)
        avail=reps[ok[reps] & (nfit[reps]>=24)]
        recent=ret[t-63:t]
        origin=(t-127)%H==0
        test=day>=pd.Timestamp('2020-01-02')
        preds=[]; pf={}
        for mode,model in models.items():
            z=phase.predict(x, mode=='personale')
            z[~ok,0]=0
            ids,weights,xx=candidates(z,vol,recent,avail,groups) if test or origin else ([],[],[])
            if origin:
                pf[mode]=(ids,weights,xx)
                if mode=='personale':pers=z[avail].copy()
                else:
                    reduced=phase.predict(x,True,reduced=True)[avail]
                    preds=(avail,pers,z[avail].copy(),reduced,*phase.history_rates[:,avail,:].copy())
            if not test:continue
            for (method,cost,lag),account in accounts.items():
                if method!=mode:continue
                signal=target(account.weights(),ids,weights,xx,z,vol,recent,model) if growth_counts[mode]>=24 else None
                if cost==15 and lag==0:
                    decision_log.append((day,mode,len(avail),len(ids),growth_counts[mode],-1 if signal is None else np.count_nonzero(signal),
                                         np.nan if signal is None else signal.sum()))
                account.open(t,o[t],signal,terminal=(t==len(dates)-1))
                account.close(c[t])
        if origin:
            pending[t]=(x,ok,vol,drop,dip,preds,base[avail].copy(),pf)
    dest=Path(destination)/market;dest.mkdir(exist_ok=True,parents=True)
    pd.DataFrame(fits,columns=['date','ticker_24','rappresentanti','origini_personale','origini_comune']).to_csv(dest/'fit.csv',index=False)
    pd.DataFrame(decision_log,columns=['date','modello','ticker_eleggibili','candidati','origini_fit','n_target_o_mantieni','quota']).to_csv(dest/'decisioni.csv.gz',index=False,float_format='%.8g')
    pd.concat(evaluation,ignore_index=True).to_csv(dest/'previsioni.csv.gz',index=False,float_format='%.8g')
    nav=[];orders=[]
    for (mode,fee,lag),account in accounts.items():
        tab=pd.DataFrame(account.nav,columns=['t','nav','esposizione','posizioni']);tab['date']=dates[tab.t]
        tab=tab.drop(columns='t').assign(modello=mode,pb=fee,ritardo=lag);nav.append(tab)
        tab=pd.DataFrame(account.orders,columns=['t','j','qty','prezzo','costo'])
        tab['date']=dates[tab.t.to_numpy(dtype=int)];tab['ticker']=names[tab.j.to_numpy(dtype=int)]
        orders.append(tab.drop(columns=['t','j']).assign(modello=mode,pb=fee,ritardo=lag))
    pd.concat(nav).to_csv(dest/'nav.csv.gz',index=False,float_format='%.12g')
    pd.concat(orders).to_csv(dest/'ordini.csv.gz',index=False,float_format='%.12g')
    print(market, dates[-1],len(evaluation),'origini valutate',flush=True)

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('market',choices=BM);parser.add_argument('cache');parser.add_argument('out')
    parser.add_argument('--end',default='2026-11-02')
    args=parser.parse_args()
    with warnings.catch_warnings():
        warnings.simplefilter('ignore',RuntimeWarning)
        run(args.cache,args.out,args.market,args.end)
