"""NAV quotidiani: stesso paniere di partenza, aperture, orizzonte e costi nominali."""
import argparse
from pathlib import Path
import sys
import tempfile
import numpy as np
import pandas as pd
from ricostruisci import HERE,PROJECT,NATIVO,TARGETS,prices,write
sys.path.insert(0,str(PROJECT/'u70'))
from riscontro import historical_u44
from review62 import shadow,drawdown
START=pd.Timestamp('2020-01-02')
END=pd.Timestamp('2026-11-02')
JULY=pd.Timestamp('2026-07-01')
CHECK=pd.Timestamp('2024-01-02')


def history44(inputs):
    with tempfile.TemporaryDirectory() as temp:
        recent=historical_u44(inputs,Path(temp))
    curves={}
    for m,tail in recent.items():
        raw=pd.read_csv(PROJECT/f'u60/results/NAV_{m}.csv.gz',parse_dates=['date'],float_precision='round_trip')
        past=raw.query("layer=='U44_COMPLETO' and role=='U44' and bps==15 and lag==0 and confirm==0 and slip==0").set_index('date').nav.sort_index()
        assert past.index[0]==START and past.index[-1]==JULY
        common=past.loc[CHECK:JULY];np.testing.assert_allclose(common.values/common.iloc[0],tail.loc[CHECK:JULY]/tail.loc[CHECK],atol=2.e-11)
        nav=pd.concat([past,past.iloc[-1]*tail[tail.index>JULY]/tail.loc[JULY]])
        assert nav.index.is_unique and nav.index[-1]==END and nav.iloc[0]==1
        curves[m]=nav*10000
    return curves


def ledger(market,model,dates,names,op,plan):
    plan=plan.sort_values('date')
    assert len(plan)==82 and plan.date.iloc[0]==START and plan.end.iloc[-1]==END
    np.testing.assert_array_equal(plan.end.values[:-1],plan.date.values[1:])
    assert (plan.a!=plan.b).all() and (plan.cluster_a!=plan.cluster_b).all()
    active=sorted(set(plan.a)|set(plan.b));indices=pd.Index(names).get_indexer(active)
    assert min(indices)>=0
    pairplan=[(r.date,r.end,(r.a,r.b),(r.a,r.b)) for r in plan.itertuples()]
    subop=op[:,indices];book=shadow(market,dates,np.array(active),subop,pairplan,'NATIVO',15,0).set_index('date')
    # Untraded targets may only be replaced on the next preannounced monthly rotation.
    plans={d:(a,b) for d,_,(a,b),_ in pairplan}
    cash=10000.;held={};last={};target=None;delay=[];overwritten=0;ord_count=0;fees=0
    for day,bar in book.iterrows():
        quotes=subop[dates.get_loc(day)]
        last.update({a:float(x) for a,x in zip(active,quotes,strict=True) if np.isfinite(x) and x>0})
        pre=cash+sum(qty*last[a] for a,qty in held.items())
        np.testing.assert_allclose(pre,bar.pre,rtol=1.e-10,atol=1.e-7)
        if day in plans:
            overwritten+=int(target is not None)
            target=plans[day];intended=day
        if target is not None and day<END:
            both=sorted(set(held)|set(target));ix=pd.Index(active).get_indexer(both)
            if np.isfinite(quotes[ix]).all() and (quotes[ix]>0).all():
                current=np.array([held.get(a,0.)*last[a] for a in both]);new=float(pre)
                for _ in range(120):
                    delta=np.array([new/2 if a in target else 0 for a in both])-current
                    mask=np.abs(delta)>1.e-8
                    fee=.0015*np.abs(delta[mask]).sum()+mask.sum()
                    updated=pre-fee
                    if abs(updated-new)<1.e-10:break
                    new=updated
                held={a:updated/2/last[a] for a in target};cash=0.
                np.testing.assert_allclose(fee,bar.fees,atol=1.e-7);assert mask.sum()==bar.orders
                fees+=fee;ord_count+=int(mask.sum())
                delay.append(dict(market=market,model=model,planned=intended,executed=day,
                                  sessions=dates.get_loc(day)-dates.get_loc(intended)))
                target=None
        np.testing.assert_allclose(cash+sum(q*last[a] for a,q in held.items()),bar.post,rtol=1.e-10,atol=2.e-7)
    assert target is None and overwritten==0 and len(delay)==82
    assert ord_count==book.orders.sum();np.testing.assert_allclose(fees,book.fees.sum(),atol=1.e-6)
    return book,delay


def metric(values):
    assert values.index.is_unique and np.isfinite(values).all() and (values>0).all()
    growth=values.iloc[-1]/values.iloc[0];years=(values.index[-1]-values.index[0]).days/365.25
    dd=values/values.cummax()-1;trough=dd.idxmin()
    return dict(start=values.index[0],end=values.index[-1],sessions=len(values),cum=growth-1,cagr=growth**(1/years)-1,
                maxdd=dd.min(),peak=values.loc[:trough].idxmax(),trough=trough,final_10000=growth*10000.)


def run(inputs,close_tr,out):
    reference=history44(inputs)
    plans=pd.read_csv(out/'SCELTE_COMUNI.csv.gz',parse_dates=['date','end'])
    summaries=[];daily=[];months=[];delays=[];counts=[];calyears=[]
    for m in ['USA','EU','TR']:
        dates,names,op,_=prices(m,inputs,Path('cache_tr'))
        count={'USA':149,'EU':165,'TR':1846}[m]
        assert len(names)==count
        frozen=pd.read_csv(NATIVO/f'MESI_{m}.csv.gz',parse_dates=['date','end'])
        frames={'U44':reference[m]}
        accounts={}
        cal=pd.read_csv(PROJECT/'u60/results/COPERTURA.csv',parse_dates=['date','end']).query('market==@m').sort_values('date')
        checkpoints=[*cal.date,cal.end.iloc[-1]]
        for mode,source in [('COMUNE',plans[plans.market==m]),('PUBBLICATO',frozen)]:
            times,ns,matrix=dates,names,op
            if mode=='PUBBLICATO' and m=='TR':
                with np.load(close_tr) as z:
                    times=pd.DatetimeIndex(z['dates']);ns=z['names'];matrix=z['close']
            for model in TARGETS:
                name=mode+'_'+model
                rows=source[(source.model==model)&(source.lag==0)]
                bk,delay=ledger(m,name,times,ns,matrix,rows)
                other=frozen[(frozen.model==model)&(frozen.lag==0)].sort_values('date')
                choices=rows.sort_values('date')
                pair_change=sum({x.a,x.b}!={y.a,y.b} for x,y in zip(choices.itertuples(),other.itertuples(),strict=True))
                counts.append(dict(market=m,model=name,names_in_price_panel=len(ns),universe_U44=count,
                                   common_names=len(set(ns)&set(names)),decisions=len(rows),
                                   orders=bk.orders.sum(),total_fees=bk.fees.sum(),rotations_delayed=sum(r['sessions']>0 for r in delay),
                                   max_delay=max(r['sessions'] for r in delay),stale_marks=(bk.stale>0).sum(),
                                   changed_vs_published=pair_change,missing_planned_outcomes=(2-rows.known).sum()))
                delays+=delay;accounts[name]=bk;frames[name]=bk.pre
        for model,nav in frames.items():
            same=model=='U44' or model.startswith('COMUNE_')
            # Same daily observation times, including local non-trading days present in U44.
            if same: np.testing.assert_array_equal(nav.index,reference[m].index)
            summaries.append(dict(market=m,model=model,**metric(nav)))
            stats=metric(nav.loc[CHECK:END])
            if model in ('U44','PUBBLICATO_ESTERO','PUBBLICATO_ESTERO2'):
                old=pd.read_csv(NATIVO/'ECONOMIA_U44.csv').set_index(['market','model'])
                row=old.loc[(m,'ESTERO2' if model=='U44' else model.removeprefix('PUBBLICATO_'))]
                # Prior U73 accounts restart with a fresh 10,000 (fixed fees depend on NAV).
                if model=='U44':
                    np.testing.assert_allclose([stats['cagr'],stats['maxdd']],[row.cagr44,row.dd44],atol=1e-8)
            table=pd.DataFrame({'market':m,'model':model,'date':nav.index,'pre':nav.values})
            if model in accounts:
                bk=accounts[model];table['fees']=bk.fees.values;table['orders']=bk.orders.values
                table['stale']=bk.stale.values;table['post']=bk.post.values
            daily.append(table)
            # Each standalone calendar return compounds to the full NAV gain.
            previous=nav.iloc[0];annual=[]
            for year,v in nav.groupby(nav.index.year):
                growth=v.iloc[-1]/previous;annual.append(growth);previous=v.iloc[-1]
                calyears.append(dict(market=m,model=model,year=year,start=v.index[0],end=v.index[-1],net=growth-1))
            np.testing.assert_allclose(np.prod(annual),nav.iloc[-1]/nav.iloc[0])
            actual=nav.index[nav.index.searchsorted(checkpoints)]
            assert len(set(actual))==83 and actual[0]==START and actual[-1]==END
            r=nav.loc[actual].pct_change().dropna()
            for a,b,v in zip(actual[:-1],actual[1:],r,strict=True):
                months.append(dict(market=m,model=model,start=a,end=b,net=v))
            np.testing.assert_allclose(np.prod(1+r),nav.iloc[-1]/nav.iloc[0])
    summary=pd.DataFrame(summaries)
    ref=summary[summary.model=='U44'][['market','cagr','maxdd','cum']].rename(columns=lambda c:c if c=='market' else c+'_U44')
    summary=summary.merge(ref,on='market',validate='many_to_one')
    for col in ['cagr','maxdd','cum']:summary['delta_'+col]=summary[col]-summary[col+'_U44']
    for name,data in [('SINTESI.csv',summary),('ANNI.csv',calyears),('NAV.csv.gz',pd.concat(daily)),('MESI.csv',months),
                      ('CONTROLLI_CONTO.csv',counts),('ESECUZIONI.csv',delays)]:
        write(pd.DataFrame(data),out/name)


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--inputs',required=True,type=Path);cli.add_argument('--tr-prezzi',required=True,type=Path)
    cli.add_argument('--out',default=HERE,type=Path);args=cli.parse_args();run(args.inputs,args.tr_prezzi,args.out)
