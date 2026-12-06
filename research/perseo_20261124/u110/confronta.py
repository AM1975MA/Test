"""Confronti abbinati fra le nove ipotesi e il controllo negli stessi periodi."""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
from prepara import project

def signatures(orders):
    grouped=orders.assign(lato=np.sign(orders.notional)).groupby('date')
    return {day:frozenset(zip(g.ticker,g.kind,g.lato)) for day,g in grouped}

def compare(folder):
    main=[];scenarios=[];all_months=[];diffs={};chips=[];annual=[];differences=[]
    for market in ('USA','EU','TR'):
        nav=pd.read_csv(folder/f'nav_{market}.csv.gz',parse_dates=['date'])
        orders=pd.read_csv(folder/f'ordini_{market}.csv.gz',parse_dates=['date'])
        clock=pd.read_csv(project/'u91/risultati/selezione_regionale.csv',parse_dates=['date'])
        clock=pd.DatetimeIndex(clock.loc[clock.market==market,'date'].sort_values())
        for (fee,lag,stress),group in nav.groupby(['pb','ritardo','senza_chip']):
            tags=dict(mercato=market,pb=fee,ritardo=lag,senza_chip=stress)
            p=group.pivot(index='date',columns='regola',values='nav')
            assert len(clock)==83 and p.reindex(clock).notna().all().all()
            r=np.log(p.loc[clock].div(p.loc[clock].shift())).iloc[1:].set_axis(clock[:-1])
            duration=pd.Series((clock[1:]-clock[:-1]).days,index=r.index)
            years=r.index.year
            limits=duration.groupby(years).count().loc[lambda s:s==12].index
            all_months.append(r.reset_index().assign(**tags))
            for rule in p.columns:
                target=p[rule]
                def growth(x,mask):return np.expm1(r.loc[mask,x].sum()*365.2425/duration.loc[mask].sum())
                full=duration>0
                best=r[rule].groupby(years).sum().reindex(limits).idxmax()
                masks={'tutto':full,'fino_2023':years<2024,'dal_2024':years>=2024,'senza_2025':years!=2025,'senza_miglior_anno':years!=best,'comune_V2':clock[1:]<=pd.Timestamp('2026-07-01')}
                for period,mask in masks.items():
                    scenarios.append(dict(**tags,regola=rule,periodo=period,mesi=mask.sum(),cagr=growth(rule,mask),u109=growth('U109',mask),miglior_anno=best))
                record=dict(**tags,regola=rule,cagr=growth(rule,full),maxdd=(target/target.cummax()-1).min(),terminale=target.iloc[-1])
                if fee==15 and lag==0:
                    old=orders[(orders.regola=='U109')&(orders.senza_chip==stress)&(orders.date<p.index[-1])]
                    curr=orders[(orders.regola==rule)&(orders.senza_chip==stress)&(orders.date<p.index[-1])]
                    first,second=signatures(old),signatures(curr)
                    differing=sorted(d for d in first.keys()|second.keys() if first.get(d)!=second.get(d))
                    record.update(sedute_con_ordine_diverso=len(differing),ordini=len(curr),stop=curr.kind.eq('STOP').sum())
                    if not stress:
                        for day in differing:
                            def describe(series):
                                return '|'.join(f"{ticker} {kind} {'BUY' if side>0 else 'SELL'}" for ticker,kind,side in sorted(series.get(day,())))
                            differences.append(dict(mercato=market,regola=rule,data=day,ordini_u109=describe(first),ordini_u110=describe(second)))
                    if not stress:
                        for year,x in r.groupby(years):
                            annual.append(dict(mercato=market,regola=rule,anno=year,mesi=len(x),rendimento=np.expm1(x[rule].sum()),u109=np.expm1(x.U109.sum())))
                        if rule!='U109':
                            diffs[(market,rule)]=(r[rule]-r.U109).to_numpy()
                        if market=='TR':
                            flags=pd.read_csv(folder/'concentrazione_TR.csv',index_col='date',parse_dates=True).iloc[:,0].reindex(p.index).shift(1,fill_value=False)
                            # Each open-to-open interval is categorized by what was known at the preceding close.
                            logret=np.log(p.shift(-1)/p).iloc[:-1]
                            for sole in (True,False):
                                batch=logret.loc[flags.iloc[:-1].eq(sole)]
                                chips.append(dict(regola=rule,VanEck_unico=sole,intervalli=len(batch),delta_log=(batch[rule]-batch.U109).sum(),rendimento=np.expm1(batch[rule].sum()),u109=np.expm1(batch.U109.sum())))
                main.append(record)
    rng=np.random.default_rng(1102026);count=12000
    keys=list(diffs);data=np.stack(list(diffs.values()),axis=1);n=data.shape[0]
    starts=rng.integers(0,n,size=(count,(n+5)//6,1))
    idx=((starts+np.arange(6))%n).reshape(count,-1)[:,:n]
    center=data.mean(axis=0)
    boot=data[idx].mean(axis=1)-center
    sd=boot.std(axis=0,ddof=1);valid=sd>1e-14
    critical=np.quantile(np.abs(boot[:,valid]/sd[valid]).max(axis=1),.95)
    intervals=[dict(mercato=m,regola=me,media_log_mensile=center[j],basso=center[j]-critical*sd[j],alto=center[j]+critical*sd[j],mesi_migliori=(data[:,j]>1e-10).sum(),mesi_peggiori=(data[:,j]<-1e-10).sum()) for j,(m,me) in enumerate(keys)]
    for name,rows in [('sintesi',main),('periodi',scenarios),('incertezza',intervals),('vanEck_TR',chips),('annuali',annual),('ordini_diversi',differences)]:
        pd.DataFrame(rows).to_csv(folder/f'{name}.csv',index=False)
    pd.concat(all_months).to_csv(folder/'mesi.csv.gz',index=False)

if __name__=='__main__':compare(Path(sys.argv[1]))
