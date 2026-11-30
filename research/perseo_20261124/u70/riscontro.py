"""Concentrazione del vantaggio, bootstrap appaiato, riferimenti storici U44."""
import argparse
from pathlib import Path
from zipfile import ZipFile
import numpy as np
import pandas as pd
from conti import HERE, PROJECT, SOURCE, drawdown


def historical_u44(inputs,out):
    reference=[]
    paths={}
    cut=pd.Timestamp("2026-07-01")
    start=pd.Timestamp("2024-01-02")
    end=pd.Timestamp("2026-11-02")
    july_check=pd.read_csv(PROJECT/'u62/results/CONFRONTO_LUGLIO.csv').query("series=='U44' and period=='COMUNE'").set_index('market')
    for market in ('USA','EU','TR'):
        raw=pd.read_csv(PROJECT/f'u60/results/NAV_{market}.csv.gz',parse_dates=['date'])
        mask="layer=='U44_COMPLETO' and role=='U44' and bps==15 and lag==0 and slip==0 and confirm==0"
        history=raw.query(mask).set_index('date').nav.sort_index().loc[start:cut]
        if market=='USA':
            path,=inputs.rglob('PERSEO_U44_VETO_ECONOMICO_USA_20261128.zip')
            with ZipFile(path) as archive:
                raw=pd.read_csv(archive.open('u44_veto/results/NAV.csv'),parse_dates=['date'])
            forward=raw.query("cost==15 and phase=='POST_LUGLIO' and model=='RICCO'")
        else:
            version='u56' if market=='EU' else 'u59'
            raw=pd.read_csv(PROJECT/version/'results/NAV.csv',parse_dates=['date'])
            forward=raw.query("bps==15 and lag==0 and confirm==0 and slip==0 and rule=='U44'")
        tail=forward.set_index('date').nav.sort_index().loc[cut:end]
        assert history.index[-1]==cut==tail.index[0] and history.index[0]==start and tail.index[-1]==end
        series=pd.concat([history,history.iloc[-1]*tail.iloc[1:]/tail.iloc[0]])
        assert series.index.is_unique and np.isfinite(series).all()
        np.testing.assert_allclose(tail.iloc[-1]/tail.iloc[0]-1,july_check.loc[market,'ret'],atol=2e-8)
        paths[market]=series
        gain=series.iloc[-1]/series.iloc[0]
        reference.append(dict(market=market,start=start,end=end,cagr=gain**(365.25/(end-start).days)-1,
                              maxdd=drawdown(series.to_numpy()),cumulative=gain-1,
                              july_oct=tail.iloc[-1]/tail.iloc[0]-1))
    pd.DataFrame(reference).to_csv(out/'U44_STORICO.csv',index=False,float_format='%.12g')
    return paths


def diagnose(out):
    table=pd.read_csv(out/'MESI.csv.gz',parse_dates=['entry','exit'])
    main=table.query('bps==15 and lag==0')
    catalog=pd.read_csv(PROJECT/'u64/results/CATALOGO_TR.csv').set_index('isin')
    indices=np.random.default_rng(7069).integers(0,34,size=(10000,6))
    idx=((indices[:,:,None]+np.arange(6))%34).reshape(-1,36)[:,:34]
    output=[]
    for market,universe in main.groupby('market'):
        base=universe[universe.model.eq('BASE')].sort_values('entry')
        for model,events in universe.groupby('model'):
            g=events.sort_values('entry')
            np.testing.assert_array_equal(g.entry,base.entry)
            v=np.log1p(g.net.to_numpy())
            b=np.log1p(base.net.to_numpy())
            exponent=365.25/(g.exit.iloc[-1]-g.entry.iloc[0]).days
            d=v-b
            upper=np.argsort(-d,kind='stable')[:3]
            neutral=v.copy()
            neutral[upper]=b[upper]
            boots=np.exp(v[idx].sum(axis=1)*exponent)-np.exp(b[idx].sum(axis=1)*exponent)
            lo,hi=np.quantile(boots,[.025,.975])
            ref=np.exp(b.sum()*exponent)-1
            q=dict(market=market,model=model,positive_months=int((d>1.e-10).sum()),negative_months=int((d< -1.e-10).sum()),
                   base_cagr=ref,cagr=np.expm1(v.sum()*exponent),neutralized_cagr=np.expm1(neutral.sum()*exponent),
                   best3='|'.join(g.entry.iloc[upper].dt.strftime('%Y-%m-%d')),
                   delta_cagr_ci_lo=lo,delta_cagr_ci_hi=hi)
            if market=='TR':
                q['xetra_choices']=sum(g[c].map(catalog.price_source).eq('XETRA_OLC108').sum() for c in ('A','B'))
                q['justetf_choices']=sum(g[c].map(catalog.price_source).eq('JUSTETF_EUR').sum() for c in ('A','B'))
                assert q['xetra_choices']+q['justetf_choices']==68
            output.append(q)
    pd.DataFrame(output).to_csv(out/'ROBUSTEZZA.csv',index=False,float_format='%.12g')


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--inputs',required=True,type=Path)
    cli.add_argument('--out',default=HERE/'results',type=Path)
    args=cli.parse_args()
    diagnose(args.out)
    historical_u44(args.inputs,args.out)
