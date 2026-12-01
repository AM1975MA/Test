"""Run from the restored U45 research working directory; see README."""
import argparse
from pathlib import Path
import pandas as pd
from engine import Study, install_engine, prep, fit_core, LiveRecorder
from quotes import HERE, JOIN, END
from conto76 import reserve_plans, run_account


def write(frame,path):
    codec={'method':'gzip','mtime':0} if path.suffix=='.gz' else None
    frame.to_csv(path,index=False,float_format='%.12g',compression=codec)


def measure(s):
    years=(s.index[-1]-s.index[0]).days/365.25
    return dict(total=s.iloc[-1]/s.iloc[0]-1,cagr=(s.iloc[-1]/s.iloc[0])**(1/years)-1,
                maxdd=(s/s.cummax()-1).min(),start=s.index[0],end=s.index[-1])


def main(market,cache,output,until=END):
    cache.mkdir(exist_ok=True,parents=True)
    out=output/market;out.mkdir(exist_ok=True,parents=True)
    study=Study()
    install_engine(study)
    ctx,ranks,plans,hist=prep(market,study,cache,out,until)
    m,fit=fit_core(study,market,ctx,ranks,out)
    q,dates,*_=ctx
    results=[];daily=[];blotter=[];validation=[];monthly=[]
    for bps in (15,30):
        live=LiveRecorder(m,fit)
        book,checks,bank=study.run(m,(bps,0,0,0),live,save=True)
        schedule,decisions,choices=reserve_plans(plans,hist,live.monthly,dates)
        write(pd.DataFrame(decisions),out/f'PIANI_{bps}.csv')
        write(pd.DataFrame(live.votes),out/f'VETO_{bps}.csv')
        write(pd.concat(choices,ignore_index=True) if choices else pd.DataFrame(columns=['ticker','date']),
              out/f'CANDIDATI_RISERVA_{bps}.csv.gz')
        for enabled,method in [(False,'CORE_CORRETTO'),(True,'U76')]:
            df,orders,qa=run_account(q,book,bank,dates,plans,live,schedule,bps/10000,enabled)
            daily.append(df.assign(bps=bps,method=method))
            blotter.append(orders.assign(bps=bps,method=method))
            validation.append(dict(market=market,bps=bps,method=method,**qa,**checks,
                       purchases=int(orders.notional.gt(0).sum()),orders=len(orders)))
            nav=df.set_index('date').nav
            periods={'INTERO':nav,'RECENTE':nav.loc[JOIN:],'PRE_LUGLIO':nav.loc[:JOIN]}
            for window,s in periods.items():
                if len(s)>1:
                    results.append(dict(market=market,bps=bps,method=method,window=window,**measure(s)))
            checkpoints=[p['day'] for p in plans]
            for a,b in zip(checkpoints,checkpoints[1:]):
                monthly.append(dict(market=market,method=method,bps=bps,start=a,end=b,net=nav[b]/nav[a]-1))
    write(pd.concat(blotter),out/'ORDINI.csv.gz')
    write(pd.concat(daily),out/'NAV.csv.gz')
    write(pd.DataFrame(results),out/'SINTESI.csv')
    write(pd.DataFrame(monthly),out/'MESI.csv')
    write(pd.DataFrame(validation),out/'AUDIT.csv')
    fits=pd.DataFrame(fit.audits).drop_duplicates()
    assert (fits.last_maturity<fits.cutoff).all()
    write(fits,out/'FIT.csv')
    print(next(r for r in results if r['method']=='U76' and r['bps']==15 and r['window']=='INTERO'),flush=True)


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('market',choices=('USA','EU','TR'))
    cli.add_argument('--until',type=pd.Timestamp,default=END)
    cli.add_argument('--cache',type=Path,default=Path('work76'))
    cli.add_argument('--out',type=Path,default=HERE/'results')
    args=cli.parse_args()
    main(args.market,args.cache,args.out,args.until)
