"""Riordino supervisionato della rosa proposta dalle sei coppie."""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.optimize import minimize
from scipy.special import expit
from scipy.stats import rankdata,spearmanr
from studio72 import MENU,OUT,features,ranks,standard_market,trade_republic


def train(model_rows):
    """Ogni mese ha lo stesso peso totale sulle famiglie osservate."""
    rows=[(x[np.isfinite(y)],y[np.isfinite(y)]>=.75) for x,y in model_rows if np.isfinite(y).any()]
    x=np.vstack([x for x,y in rows])
    y=np.concatenate([y for x,y in rows])
    weight=np.concatenate([np.full(len(y),1/(len(rows)*len(y))) for x,y in rows])
    def loss(theta):
        z=theta[0]+x@theta[1:]
        error=(expit(z)-y)*weight
        return (weight@(np.logaddexp(0,z)-y*z)+.02*sum(theta[1:]**2),
                np.r_[error.sum(),error@x+.04*theta[1:]])
    fit=minimize(loss,np.zeros(x.shape[1]+1),jac=True,method='L-BFGS-B',options={'ftol':1.e-12,'gtol':1.e-8})
    if not fit.success:
        raise RuntimeError(fit.message)
    return fit.x


def run(m,out):
    base=pd.read_csv(out/f'MESI_{m.label}.csv.gz')
    fitlog=pd.read_csv(out/f'FIT_{m.label}.csv.gz').set_index('date')
    orders=np.load(out/f'RANK_{m.label}.npz')
    history=[];rows=[];details=[];audit=[];literal=[]
    extra={name:np.zeros_like(orders['RIF_U69']) for name in ['RICOMBINA','VOTI']}
    stamps=list(orders['dates']); last_cut=None
    for month in m.months:
        day=m.dates[month.entry];stamp=str(day.date())
        if stamp not in stamps:
            continue
        t=stamps.index(stamp)
        cut=pd.Timestamp(fitlog.loc[stamp,'cutoff'])
        pool,_,_=features(m,month,month.entry-1)
        ids=np.flatnonzero(orders['RIF_U69'][t]>0)
        name2id=dict(zip(m.names[month.reps[ids]],ids,strict=True))
        picks=base[(base.date==stamp)&(base.lag==0)].set_index('model')
        pairs={key:np.asarray([name2id[v] for v in [row.a,row.b] if pd.notna(v)],int) for key,row in picks.iterrows()}
        nominees=np.unique(np.concatenate([pairs[key] for key in MENU]))
        pos=np.column_stack([orders[key][t,nominees] for key in MENU])
        named=np.column_stack([np.isin(nominees,pairs[key]) for key in MENU])
        freq=named.mean(axis=1)
        history_now=[v for v in history if v[0]<cut]
        past=history_now[-48:]
        freq_past=np.full(len(nominees),.25)
        if past:
            y=np.stack([r[2][nominees] for r in past[-24:]])
            freq_past=(2+(y>=.75).sum(axis=0))/(8+np.isfinite(y).sum(axis=0))
        x=np.column_stack([1-(rankdata(pos,axis=0)-.5)/len(pos),1/np.sqrt(pos),named,freq,freq_past])
        if cut!=last_cut:
            weights=train([(v[1],v[2][v[3]]) for v in past]) if len(past)>=8 else None
        last_cut=cut
        vote_order=np.lexsort((m.families[nominees],pos[:,0],-freq))
        pred=expit(weights[0]+x@weights[1:]) if weights is not None else np.full(len(x),np.nan)
        model_order=np.lexsort((m.families[nominees],-pred)) if weights is not None else vote_order
        native=ids[np.argsort(orders['RIF_U69'][t,ids])]
        for key,o in [('VOTI',vote_order),('RICOMBINA',model_order)]:
            offered=nominees[o]
            ordered=np.r_[offered,native[~np.isin(native,offered)]]
            offered=offered[month.groups[offered]>=0]
            viable=offered[month.groups[offered]!=month.groups[offered[0]]] if len(offered) else []
            use_base=(key=='RICOMBINA' and weights is None) or len(viable)==0
            if use_base:
                pairs[key]=pairs['RIF_U69'];ordered=native
            else:
                pairs[key]=np.array([offered[0],viable[0]])
            extra[key][t,ordered]=np.arange(1,len(ids)+1)
        audit.append(dict(market=m.label,date=stamp,cutoff=str(cut.date()),mature=len(past),
                          last_outcome=str(past[-1][0].date()) if past else '',nominees=len(nominees),
                          coefficients='' if weights is None else '|'.join(f'{v:.12g}' for v in weights)))
        for j,f in enumerate(nominees):
            details.append(dict(market=m.label,date=stamp,family=m.families[f],ticker=m.names[month.reps[f]],
                        prob=pred[j],nominated=int(named[j].sum()),prior=freq_past[j],selected=f in pairs['RICOMBINA']))
        for lag in (0,1):
            gross=np.log(m.execution[month.end+lag,month.reps[pool]]/m.execution[month.entry+lag,month.reps[pool]])
            future=np.full(len(m.families),np.nan);future[pool]=ranks(gross)
            actual_rank=np.full(len(m.families),np.nan);valid=pool[np.isfinite(gross)]
            actual_rank[valid]=rankdata(-gross[np.isfinite(gross)],method='min')
            for key,selected in pairs.items():
                target=future[selected]
                literal.append(dict(market=m.label,date=stamp,lag=lag,model=key,
                           strict2=int((actual_rank[selected]<=2).sum()),first=int((actual_rank[selected]==1).sum()),
                           topdecile=int((target>=.9).sum()),known=int(np.isfinite(target).sum()),n_observed=len(valid)))
                if key not in extra:
                    continue
                rank=extra[key][t];good=ids[np.isfinite(future[ids])]
                top=ids[rank[ids]<=10]
                a,b=(m.names[month.reps[selected]] if len(selected) else ('',''))
                ic=spearmanr(-rank[good],future[good]).statistic
                if np.array_equal(rank,orders['RIF_U69'][t]):
                    ic=base[(base.date==stamp)&(base.lag==lag)&(base.model=='RIF_U69')].iloc[0].ic
                rows.append(dict(market=m.label,date=stamp,end=str(m.dates[month.end].date()),lag=lag,model=key,
                         a=a,b=b,cluster_a=month.groups[selected[0]] if len(selected) else -1,
                         cluster_b=month.groups[selected[1]] if len(selected) else -1,hit=int((target>=.75).sum()),
                         known=int(np.isfinite(target).sum()),bought=len(selected),pct_a=target[0] if len(selected) else np.nan,
                         pct_b=target[1] if len(selected) else np.nan,ic=ic,top10hit=int((future[top]>=.75).sum()),
                         top10known=int(np.isfinite(future[top]).sum())))
            if lag==0:
                history.append((m.dates[month.end],x.copy(),future.copy(),nominees.copy()))
    np.savez_compressed(out/f'RANK_ROSA_{m.label}.npz',dates=orders['dates'],families=orders['families'],**extra)
    for name,data in [('RICOMBINA',rows),('NOMINATI',details),('FIT_ROSA',audit),('OBIETTIVI',literal)]:
        pd.DataFrame(data).to_csv(out/f'{name}_{m.label}.csv.gz',index=False,float_format='%.12g',
                                  compression={'method':'gzip','mtime':0})


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--inputs',required=True,type=Path);cli.add_argument('--tr-prezzi',required=True,type=Path)
    cli.add_argument('--out',default=OUT,type=Path)
    args=cli.parse_args()
    for market in ('USA','EU','TR'):
        print(market,flush=True)
        run(trade_republic(args.tr_prezzi) if market=='TR' else standard_market(market,args.inputs),args.out)
