"""Esecuzione riproducibile con origine temporale crescente e riscontro sui prefissi."""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
from fonti import HERE,MARKETS,preparation,u46
from selezione import COLS,load
from conto import account,metrics,ranking


def write(frame,path):
    compression={'method':'gzip','mtime':0} if path.suffix=='.gz' else None
    frame.to_csv(path,index=False,float_format='%.11g',compression=compression)


def append(items,key,frame,labels):
    items.setdefault(key,[]).append(frame.assign(**labels))


def run_market(m,cache,out,validate):
    cluster=u46(cache); panel=load(m,cache,cluster)
    audit=panel.audit.copy();write(audit,out/f'CANDIDATI_{m}.csv.gz')
    cols=['date','known','end','ticker','role','rank','y',*COLS,'ridge','faber','training','latest','slope']
    write(panel.data[cols],out/f'PREVISIONI_{m}.csv.gz')
    if validate:
        cut=pd.Timestamp('2024-10-15'); pre=load(m,cache,cluster,cut)
        cols1=['date','ticker','reason','ridge','faber','training','latest','slope']
        x=panel.data.loc[panel.data.date<=cut,cols1].reset_index(drop=True);y=pre.data[cols1].reset_index(drop=True)
        pd.testing.assert_frame_equal(x,y,atol=1.e-12,rtol=1.e-12)
    results={};summ=[];ranks=[];checks=[]
    for fee,lag in [(15,0),(30,0),(15,1),(30,1)]:
        base=None
        for method in ['BASE','FABER','RIDGE']:
            labels=dict(market=m,bps=fee,lag=lag,method=method)
            sig,orders,nav=account(panel,method.lower() if method!='BASE' else 'BASE',fee,lag)
            perf,monthly,daily=metrics(panel,method,fee,lag,sig,orders,nav)
            if validate:
                prefix_sig,_,prefix_nav=account(pre,method.lower() if method!='BASE' else 'BASE',fee,lag)
                pd.testing.assert_series_equal(prefix_nav,nav.reindex(prefix_nav.index),rtol=1e-10,atol=1e-9)
                subset=sig.loc[sig.date.isin(prefix_sig.date),['date','proposal','selected','status']].reset_index(drop=True)
                pd.testing.assert_frame_equal(subset,prefix_sig[subset.columns].reset_index(drop=True))
                checks.append(dict(**labels,cut=cut,score_rows=len(x),matched_decisions=len(subset),matched_nav=len(prefix_nav)))
            if base is None:base=monthly.net.to_numpy()
            diff=monthly.net.to_numpy()-base;monthly['delta']=diff
            rng=np.random.default_rng(8701);starts=rng.integers(len(diff),size=(5000,(len(diff)+5)//6))
            blocks=(starts[:,:,None]+np.arange(6))%len(diff);draws=diff[blocks.reshape(5000,-1)[:,:len(diff)]].mean(axis=1)
            lo,hi=np.percentile(draws,[2.5,97.5]);perf.update(delta_medio=diff.mean(),lo95=lo,hi95=hi)
            summ.append(dict(**labels,**perf));append(results,'SCELTE',sig,labels);append(results,'ORDINI',orders,labels);append(results,'NAV',daily,labels);append(results,'MESI',monthly,labels)
            if (fee,lag)==(15,0):
                rk=ranking(panel,method.lower() if method!='BASE' else 'BASE',sig)
                append(results,'RANK_MESI',rk,labels)
                ranks.append(dict(**labels,mesi=len(sig),mesi_ic=rk.spearman.count(),ic=rk.spearman.mean(),mesi_hit=rk.best.count(),hit=rk.best.mean(),recall=rk.top2_recall.mean(),
                                  cause_no_duo=panel.plans.loc[(panel.plans.index>=sig.date.min())&(panel.plans.index<=sig.date.max()),'a'].isna().sum()))
    for name,lst in results.items():write(pd.concat(lst,ignore_index=True),out/f'{name}_{m}.csv.gz')
    write(pd.DataFrame(summ),out/f'SINTESI_{m}.csv');write(pd.DataFrame(ranks),out/f'RANK_{m}.csv')
    if validate:write(pd.DataFrame(checks),out/f'PREFISSO_{m}.csv')
    print(m,pd.DataFrame(summ).query('bps==15 and lag==0')[['method','changes','delta_medio','lo95','hi95','cagr','maxdd']].to_string(index=False),flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--inputs',required=True,type=Path);p.add_argument('--cache',type=Path,required=True)
    p.add_argument('--out',type=Path,default=HERE/'results');p.add_argument('--market',choices=list(MARKETS));p.add_argument('--prepared',action='store_true',help='Riutilizza la cache già preparata e verificata');p.add_argument('--no-prefix',action='store_true')
    args=p.parse_args();cache=args.cache.resolve();out=args.out.resolve();out.mkdir(parents=True,exist_ok=True)
    if not args.prepared:
        hashes=preparation(args.inputs,cache);write(hashes.rename('sha256').reset_index(),out/'INPUT_ESTERNI.csv')
    for market in ([args.market] if args.market else MARKETS):run_market(market,cache,out,not args.no_prefix)
