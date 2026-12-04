"""Publish paired counts, standard paths, uncertainty, temporal attribution and matched windows."""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
from panel import BM,OUT,PROJECT
from study import FIRST,LAST,CUT,DEVEND,save
from ledger94 import summary


def collect(cache,which):
    return pd.concat([pd.read_csv(cache/f'{m}_{which}') for m in BM],ignore_index=True)


def annual(nav):
    return (nav.iloc[-1]/nav.iloc[0])**(365.2425/(nav.index[-1]-nav.index[0]).days)-1


def run(cache):
    s=collect(cache,'conti.csv.gz')
    rs=collect(cache,'rosa_conti.csv.gz')
    ns=collect(cache,'nativo_conti.csv.gz')
    qs=collect(cache,'opportunita.csv')
    save(pd.concat([s.assign(motore='mensile'),rs.assign(motore='mensile'),ns.assign(motore='nativo')],ignore_index=True),OUT/'conti.csv.gz')
    save(qs,OUT/'opportunita.csv')
    fit=pd.concat([pd.read_csv(cache/f'{m}_coeff.csv').assign(market=m) for m in BM],ignore_index=True)
    save(fit,OUT/'fit.csv.gz')
    ps=collect(cache,'decisioni.csv.gz')
    first=[]
    for m in BM:
        g=pd.read_pickle(cache/(m+'.pkl'))
        g=g[(g.date>=FIRST)&g.date.le(LAST)]
        first.append(g[['date','known','ticker','family','cluster','bm_cluster','forecast','mom252','resid6','positive','market_on']].assign(market=m))
    scores=pd.concat(first)
    for year,g in scores.groupby(scores.date.dt.year):
        save(g,OUT/f'punteggi_{year}.csv.gz')
    save(pd.concat([ps,collect(cache,'rosa_decisioni.csv.gz'),collect(cache,'a_fisso.csv')]),OUT/'decisioni.csv.gz')
    save(collect(cache,'nativo_novembre.csv.gz'),OUT/'novembre.csv')
    save(collect(cache,'nativo_prefix.csv.gz'),OUT/'prefisso_nativo.csv')
    mo=collect(cache,'ordini.csv.gz').query("sample=='main'")
    ro=collect(cache,'rosa_ordini.csv.gz')
    no=collect(cache,'nativo_ordini.csv.gz')
    save(pd.concat([mo.assign(motore='mensile'),ro.assign(motore='mensile'),no.assign(motore='nativo')],ignore_index=True),OUT/'ordini.csv.gz')
    mon=collect(cache,'nav.csv.gz').query("sample=='main'")
    rosanav=collect(cache,'rosa_nav.csv.gz')
    nv=collect(cache,'nativo_nav.csv.gz')
    allnav=pd.concat([mon.assign(motore='mensile',slip=0),rosanav.assign(motore='mensile',slip=0),nv.assign(motore='nativo')],ignore_index=True)
    allnav['date']=pd.to_datetime(allnav.date)
    allnav['rule']=allnav.motore.str.upper()+'_'+allnav.method
    standard=allnav.query('bps==15 and lag==0 and slip==0')
    save(standard.pivot(index=['market','date'],columns='rule',values='nav').reset_index(),OUT/'nav_standard.csv.gz')
    monthly=[]
    for m in BM:
        dates=pd.DatetimeIndex(pd.read_csv(PROJECT/'u91/risultati/selezione_regionale.csv',parse_dates=['date']).query('market==@m').date)
        for (rate,lag,slip,rule),g in allnav[allnav.market.eq(m)].groupby(['bps','lag','slip','rule']):
            v=g.set_index('date').nav.reindex(dates).dropna()
            assert v.index[0]==FIRST
            monthly.append(pd.DataFrame(dict(date=v.index[:-1],end=v.index[1:],net=v.values[1:]/v.values[:-1]-1)).assign(market=m,bps=rate,lag=lag,slip=slip,rule=rule))
    mo=pd.concat(monthly)
    wide=mo.pivot(index=['market','bps','lag','slip','date','end'],columns='rule',values='net')
    save(wide.reset_index(),OUT/'mensili.csv.gz')
    # Contiguous native V2 span, with identical entry and exit dates for every comparator.
    e=standard[standard.market.eq('EU')].pivot(index='date',columns='rule',values='nav')
    end=e.MENSILE_ETF_TRADER_V2.last_valid_index()
    matched=[]
    for phase,begin in [('matched',FIRST),('confirm_matched',CUT)]:
        for rule in ['MENSILE_ETF_TRADER_V2','MENSILE_MOM252','MENSILE_U91_MENSILE','MENSILE_INDICE','NATIVO_CONTROLLO','NATIVO_ROSA_SECONDA']:
            nav=e.loc[begin:end,rule]
            matched.append(dict(phase=phase,rule=rule,start=begin,end=end,cagr=annual(nav),maxdd=(nav/nav.cummax()-1).min()))
    save(pd.DataFrame(matched),OUT/'v2_stesse_date.csv')
    # Synchronized months and blocks, one family covering all compared new algorithms and markets.
    refs=['NATIVO_CONTROLLO','MENSILE_INDICE']
    variants=['MENSILE_NUCLEO_ML','MENSILE_MOM252','MENSILE_TOP2_ML','MENSILE_NUCLEO_RESIDUO',
              'NATIVO_ROSA_RANGO','NATIVO_ROSA_SECONDA','NATIVO_U91_A_FISSO']
    w=wide.xs((15,0,0),level=['bps','lag','slip']).reset_index()
    w['month']=w.date.dt.to_period('M')
    per=[]
    for m in BM:
        h=w[w.market.eq(m)].set_index('month')
        for rule in variants:
            for ref in refs:
                per.append((h[rule]-h[ref]).rename((m,rule,ref)))
    dd=pd.concat(per,axis=1)
    intervals=[];years=[]
    for phase,block in [('full',dd),('dev',dd.loc[:'2023-11']),('confirm',dd.loc['2024-01':])]:
        v=block.to_numpy();assert np.isfinite(v).all()
        n=len(block);rng=np.random.default_rng(9412)
        starts=rng.integers(n,size=(6000,(n+5)//6))
        indices=((starts[:,:,None]+np.arange(6))%n).reshape(len(starts),-1)[:,:n]
        av=v.mean(axis=0)
        draws=np.vstack([v[x].mean(axis=1) for x in np.array_split(indices,12)])
        se=draws.std(axis=0,ddof=1)
        z=np.divide(draws-av,se,out=np.zeros_like(draws),where=se>1e-14)
        q=np.quantile(np.abs(z).max(axis=1),.95)
        for j,(m,rule,ref) in enumerate(dd.columns):
            intervals.append(dict(phase=phase,market=m,rule=rule,ref=ref,months=n,mean_delta=av[j],
                lo=av[j]-q*se[j],hi=av[j]+q*se[j],single_lo=np.quantile(draws[:,j],.025),single_hi=np.quantile(draws[:,j],.975),
                better=(v[:,j]>1e-10).sum(),worse=(v[:,j]<-1e-10).sum()))
    save(pd.DataFrame(intervals),OUT/'intervalli.csv')
    for m,g in w.groupby('market'):
        for year,sub in g.groupby(g.date.dt.year):
            y={'market':m,'year':year,'months':len(sub)}
            for rule in [*refs,'NATIVO_ROSA_SECONDA','NATIVO_U91_A_FISSO','MENSILE_U91_MENSILE']:
                y[rule]=np.prod(1+sub[rule])-1
            years.append(y)
    save(pd.DataFrame(years),OUT/'anni.csv')
    stress=[]
    for (m,rate,lag),g in wide.xs(0,level='slip').reset_index().groupby(['market','bps','lag']):
        for phase,t in [('full',g),('confirm',g[g.date>=CUT])]:
            yrs=(t.end.iloc[-1]-t.date.iloc[0]).days/365.2425
            for ref in refs:
                def compound(x):return np.prod(1+x)**(1/yrs)-1
                test=t.NATIVO_ROSA_SECONDA;ctrl=t[ref]
                delta=np.log1p(test)-np.log1p(ctrl)
                ix=delta.idxmax()
                # Replace only the relative return in the most favourable month with zero.
                out=test.copy();out.at[ix]=ctrl.at[ix]
                stress.append(dict(market=m,bps=rate,lag=lag,phase=phase,ref=ref,delta_cagr=compound(test)-compound(ctrl),
                               best=t.loc[ix,'date'],without_best=compound(out)-compound(ctrl)))
    save(pd.DataFrame(stress),OUT/'dipendenza_mese.csv')


if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('cache',type=Path);run(a.parse_args().cache)
