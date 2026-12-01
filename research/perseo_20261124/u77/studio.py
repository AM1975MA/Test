"""Chronological feature tests using U76 quote masks and ETF Trader's documented definitions."""
import argparse
from dataclasses import dataclass
from pathlib import Path
import sys
import numpy as np
import pandas as pd
from scipy.stats import rankdata

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'u76'))
from selection import MARKET_FACTOR, scores, latest
from quotes import START, END, archive, quote_frame

SESSION=('overnight21','intraday21','overnight63','intraday63','gap_share63','gap_reversal63')
RESIDUAL=('resid21','resid63','down_beta126','corr_stress63')
FLOW=('signed_flow21','signed_flow63','impact_change','volume_price_corr63','volume_trend63')
FAMILIES={'SESSION':SESSION,'RESIDUAL':RESIDUAL,'JOINT':SESSION+RESIDUAL,'FLOW':FLOW,'FLOW21':('signed_flow21',)}
NB=10


def features(op,cl,vol,market):
    """For a single signal date; input panels already end on or before that date."""
    ret=np.log(cl).diff()
    factor=ret[MARKET_FACTOR[market]]
    bet=ret.rolling(126,min_periods=100).cov(factor).div(factor.rolling(126,min_periods=100).var(),axis=0).shift(1)
    resid=ret-bet.mul(factor,axis=0)
    on=np.log(op/cl.shift());intr=np.log(cl/op)
    s={}
    for h in (21,63):
        s[f'overnight{h}']=on.tail(h).sum(min_count=h)
        s[f'intraday{h}']=intr.tail(h).sum(min_count=h)
        s[f'resid{h}']=resid.tail(h).sum(min_count=h)
    late=on.tail(63);inside=intr.tail(63)
    s['gap_share63']=(late.var()/(late.var()+inside.var())).where(late.count().eq(63)&inside.count().eq(63))
    s['gap_reversal63']=late.rolling(63).corr(inside).iloc[-1]
    dn=factor.clip(upper=0); vv=dn.rolling(126,min_periods=100).var().iloc[-1]
    s['down_beta126']=ret.rolling(126,min_periods=100).cov(dn).iloc[-1]/vv
    s['corr_stress63']=ret.clip(upper=0).rolling(63).corr(dn).iloc[-1]
    if vol is not None:
        for h in (21,63):
            s[f'signed_flow{h}']=(np.sign(ret)*vol).tail(h).sum(min_count=h)/vol.tail(h).sum(min_count=h)
        impact=ret.abs()/(cl*vol)
        s['impact_change']=np.log(impact.rolling(21).mean().iloc[-1]/impact.rolling(126).mean().iloc[-1])
        s['volume_price_corr63']=ret.rolling(63).corr(np.log(vol).diff()).iloc[-1]
        s['volume_trend63']=np.log(vol.rolling(21).mean().iloc[-1]/vol.rolling(63).mean().iloc[-1])
    return pd.DataFrame(s).replace([np.inf,-np.inf],np.nan)


def raw_volumes(names,dates):
    lookup=pd.read_csv(HERE.parent/'u59/results/RACCORDO_ISIN.csv.gz').set_index('isin')
    values={}
    with archive('OLC108_ETF_EUR_UNIVERSO_AMPIO_20261115.zip') as source:
        for t in names:
            bars=quote_frame(source,'OLC108/data/prices/'+lookup.at[t,'symbol']+'.csv.gz')
            values[t]=bars.volume.where(bars.observed & bars.volume.gt(0))
    return pd.DataFrame(values,index=dates)


def make_events(market,cache,until):
    with np.load(cache/f'{market}_quotes.npz') as data:
        dates=pd.DatetimeIndex(data['dates'])
        take=dates<=until
        names=data['names'];dates=dates[take]
        op,cl=(pd.DataFrame(data[k][take],index=dates,columns=names) for k in ('O','C'))
    scores_local=scores(market).loc[:until]
    traded=dates[dates>=START]; days=traded[~traded.to_period('M').duplicated()]
    plans=[]; referenced=set()
    for day in days:
        stamp,ss=latest(scores_local,day)
        eligible=ss.reindex(names).where(cl.loc[:stamp].iloc[-1].gt(0)).dropna()
        best=eligible.nlargest(NB,keep='all')
        valid=len(best)==NB and best.is_unique
        chosen=best.index[:NB]
        plans.append((day,stamp,eligible.loc[chosen],valid))
        referenced.update(chosen)
    ref=MARKET_FACTOR[market];referenced.add(ref)
    vol=raw_volumes(sorted(referenced),dates) if market=='TR' else None
    events=[]
    for i,(day,stamp,native,valid) in enumerate(plans):
        ts=list(dict.fromkeys([*native.index,ref]))
        # 126 previous daily returns for beta + 63 residual returns and prior close.
        c=cl.loc[:stamp,ts].tail(200);o=op.loc[c.index,ts]
        v=None if vol is None else vol.loc[c.index,ts]
        f=features(o,c,v,market).loc[native.index]
        f['native']=native
        mature=days[i+1] if i+1<len(days) else pd.NaT
        f['y']=op.loc[mature,native.index]/op.loc[day,native.index]-1 if pd.notna(mature) else np.nan
        events.append((day,stamp,mature,valid,f))
    return events


def scaled_rank(values):
    return (rankdata(values,method='average')-1)/max(1,len(values)-1)


def residual(values,base):
    design=np.column_stack([np.ones(len(base)),base,base**2])
    return values-design@np.linalg.lstsq(design,values,rcond=None)[0]


def corr(a,b):
    if len(a)<3 or np.std(a)<1e-12 or np.std(b)<1e-12:return np.nan
    return float(np.corrcoef(a,b)[0,1])


def ic(a,b):
    return corr(rankdata(a),rankdata(b))


def scorecard(raw,new,y):
    mask=np.isfinite(y)
    if mask.sum()<8:return dict(ic_base=np.nan,ic_new=np.nan,top1_base=np.nan,top1_new=np.nan,
                                top2_base=np.nan,top2_new=np.nan,pair_base=np.nan,pair_new=np.nan)
    out={}
    for label,s in [('base',raw),('new',new)]:
        out['ic_'+label]=ic(s[mask],y[mask])
        picks=np.argsort(-s,kind='stable')[:2]
        leaders=np.argsort(-np.where(mask,y,-np.inf),kind='stable')[:2]
        # Counts of exact winners require outcomes for the whole ex-ante shortlist.
        out['top1_'+label]=float(picks[0]==leaders[0]) if mask.all() else np.nan
        out['top2_'+label]=len(set(picks)&set(leaders))/2 if mask.all() else np.nan
        out['pair_'+label]=np.mean(y[picks]) if mask[picks].all() else np.nan
    return out


@dataclass
class Observation:
    maturity: object
    xx: object
    xy: object
    delta: float


def run_family(events,market,mode):
    observations=[];decisions=[];changes=[];details=[];coeff=[]
    for day,stamp,maturity,valid,f in events:
        # Keep label-bearing observations separate until their last required open precedes this signal.
        known=[r for r in observations if pd.notna(r.maturity) and r.maturity<stamp]
        train=[r for r in known if r.xx is not None]
        history=[r for r in known if np.isfinite(r.delta)][-12:]
        gate_avg=np.mean([r.delta for r in history]) if len(history)==12 else np.nan
        native=f.native.to_numpy();base=scaled_rank(native); proposed=native.copy()
        ff=f[list(FAMILIES[mode])];good=ff.notna().all(axis=1).to_numpy()
        model_ready=valid and good.sum()>=8 and len(train)>=24
        pred=np.full(len(f),np.nan); orth=np.nan; xx=xy=None
        if valid and good.sum()>=8:
            ranked=np.column_stack([scaled_rank(ff.loc[good,k]) for k in ff])
            x=residual(ranked,base[good])
            if model_ready:
                beta=np.linalg.solve(sum(r.xx for r in train)/len(train)+.1*np.eye(x.shape[1]),
                                     sum(r.xy for r in train)/len(train))
                pred[good]=x@beta
                coeff.extend(dict(day=day,market=market,mode=mode,feature=k,weight=b) for k,b in zip(ff,beta))
                if np.ptp(pred[good])>1e-12:
                    adjusted=base[good]+.25*(scaled_rank(pred[good])-.5)
                    # Preserve unscored names. Resolve equal corrected ranks with the original score.
                    order=np.lexsort((-native[good],-adjusted.round(12)))
                    destinations=np.flatnonzero(good)[order]
                    proposed[destinations]=np.sort(native[good])[::-1]
            # The next-open label affects later dates only; its maturity is attached below.
            y=f.y.to_numpy()[good]; seen=np.isfinite(y)
            if seen.sum()>=8 and pd.notna(maturity):
                design=residual(x[seen],base[good][seen])
                target=residual(scaled_rank(y[seen]),base[good][seen])
                xx=design.T@design/len(target);xy=design.T@target/len(target)
                if model_ready:orth=corr(residual(pred[good][seen],base[good][seen]),target)
        active=model_ready and np.isfinite(gate_avg) and gate_avg>0
        applied=proposed if active else native
        shadow=scorecard(native,proposed,f.y.to_numpy())
        actual=scorecard(native,applied,f.y.to_numpy())
        delta=shadow['ic_new']-shadow['ic_base'] if model_ready else np.nan
        observations.append(Observation(maturity,xx,xy,delta))
        rec=dict(market=market,mode=mode,day=day,signal=stamp,maturity=maturity,covered=int(good.sum()),fit_months=len(train),
                 fit_last=max((r.maturity for r in train),default=pd.NaT),gate_last=max((r.maturity for r in history),default=pd.NaT),
                 gate_delta=gate_avg,ready=model_ready,active=active,orth_ic=orth,
                 changed_top2=set(np.argsort(-native)[:2])!=set(np.argsort(-applied)[:2]))
        decisions.append({**rec,**{'shadow_'+k:v for k,v in shadow.items()},**actual})
        for i,t in enumerate(f.index):
            details.append(dict(market=market,mode=mode,day=day,signal=stamp,ticker=t,native=native[i],
                                innovation=pred[i],proposed=proposed[i],applied=applied[i]))
            if applied[i]!=native[i]:changes.append((stamp,t,applied[i]))
    return decisions,changes,details,coeff


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('market',choices=['USA','EU','TR']);parser.add_argument('--until',type=pd.Timestamp,default=END)
    parser.add_argument('--cache',type=Path,default=Path('work76'));parser.add_argument('--out',type=Path,required=True)
    arg=parser.parse_args();out=arg.out/arg.market;out.mkdir(parents=True,exist_ok=True)
    events=make_events(arg.market,arg.cache,arg.until);dec=[];scoreset=[];co=[]
    for mode in FAMILIES:
        if mode in ('FLOW','FLOW21') and arg.market!='TR':continue
        d,_,s,w=run_family(events,arg.market,mode);dec.extend(d);scoreset.extend(s);co.extend(w)
    pd.DataFrame(dec).to_csv(out/'MESI.csv',index=False,float_format='%.15g')
    for data,name,cols in [(scoreset,'PUNTEGGI',['market','mode','day','signal','ticker','native','innovation','proposed','applied']),
                           (co,'COEFFICIENTI',['day','market','mode','feature','weight'])]:
        pd.DataFrame(data,columns=cols).to_csv(out/(name+'.csv.gz'),index=False,float_format='%.17g',compression={'method':'gzip','mtime':0})
    panels=pd.concat([e[-1].assign(day=e[0],signal=e[1],maturity=e[2]).rename_axis('ticker').reset_index() for e in events])
    panels.to_csv(out/'FEATURE_ESITI.csv.gz',index=False,float_format='%.15g',compression={'method':'gzip','mtime':0})


if __name__=='__main__':main()
