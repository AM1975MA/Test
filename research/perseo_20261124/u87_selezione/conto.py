"""Conto diagnostico mensile, quote frazionarie e ordini netti per strumento."""
from collections import defaultdict
import numpy as np
import pandas as pd
from fonti import MARKETS


def weights(plan,second,benchmark):
    out=defaultdict(float)
    if plan.a:out[plan.a]+=plan.core/2
    if second:out[second]+=plan.core/2
    if plan.bench:out[benchmark]+=plan.bench
    return dict(out)


def orders(units,cash,prices,aim,rate):
    assets=set(units)|set(aim)
    vals={t:float(prices[t]) for t in assets}
    if not all(np.isfinite(v) and v>0 for v in vals.values()):return None
    gross=cash+sum(q*vals[t] for t,q in units.items());net=gross
    for _ in range(40):
        trade={t:net*aim.get(t,0)-units.get(t,0)*vals[t] for t in sorted(assets)}
        trade={t:v for t,v in trade.items() if abs(v)>gross*1e-10}
        fee=sum(1+abs(v)*rate for v in trade.values())
        if abs(gross-fee-net)<1e-8: break
        net=gross-fee
    else: raise ArithmeticError('La commissione non converge')
    return gross,trade,fee


def account(p,method,bps,lag,stop=None):
    rate=bps/10000.;bm=MARKETS[p.market]; dates=p.opens.index
    # Restrict capital and statistics to the same evaluation dates in all arms.
    forms=p.plans.loc['2022-01-01':].index
    if stop:forms=forms[forms<=stop]
    endpoint=forms[-1]; first=forms[0];finish=dates[dates.get_loc(endpoint)+lag]
    cutoff=(stop or finish); end=min(finish,cutoff)
    # The signal is formed before nominal rotation, even in the delayed scenario.
    marks=p.opens.fillna(p.closes.ffill().shift()); previous=p.closes.ffill().shift()
    records=[]; allorders=[]; nav=[];cash=10000.;units={};pending=None
    groups=dict(tuple(p.data.groupby('date',sort=False)))
    for i,day in enumerate(dates):
        if day<first or day>end:continue
        pr=marks.iloc[i]; value=cash+sum(q*pr[t] for t,q in units.items());assert np.isfinite(value) and value>0
        nav.append({'day':day,'nav':value});
        if day==end:break
        if day in forms and day<endpoint:
            plan=p.plans.loc[day]; b=plan.b if pd.notna(plan.b) else None
            g=groups.get(day,p.data.iloc[:0]); alts=g[g.role=='alt']; chosen=b; proposal=None
            pred=excess=hurdle=estimated_nav=np.nan;status='riferimento' if method=='BASE' else 'nessuna_coppia_o_fit'
            if method!='BASE' and b and len(alts) and alts[method].notna().any():
                maximum=alts[method].max(); winners=alts[alts[method]==maximum]
                if len(winners)==1:
                    proposal=winners.iloc[0].ticker;pred=maximum
                    fixed=orders(units,cash,previous.iloc[i],weights(plan,b,bm),rate)
                    change=orders(units,cash,previous.iloc[i],weights(plan,proposal,bm),rate)
                    if fixed is not None and change is not None:
                        estimated_nav=fixed[0];hurdle=max(change[2]-fixed[2],0.);excess=pred*plan.core*.5*estimated_nav
                        status='sotto_soglia'
                        if excess>hurdle:
                            chosen=proposal;status='sostituzione'
                    else: status='prezzo_stima_assente'
                else: status='parita'
            selection=dict(date=day,a=plan.a,b=b,proposal=proposal,selected=chosen,core=plan.core,bench=plan.bench,
                    predicted=pred,expected_value=excess,incremental_cost=hurdle,signal_nav=estimated_nav,status=status,
                    earliest=dates[i+lag],executed=pd.NaT,days_deferred=np.nan)
            if pending is not None: pending[2]['fill_status']='annullato_dal_nuovo_segnale'
            records.append(selection);pending=(i+lag,weights(plan,chosen,bm),selection)
        if pending is not None and i>=pending[0]:
            target_i,goal,decision=pending
            quoted=p.opens.iloc[i];fill=orders(units,cash,quoted,goal,rate)
            if fill is None:continue
            _,trades,fees=fill
            for t,amt in trades.items():
                units[t]=units.get(t,0.)+amt/quoted[t];charge=abs(amt)*rate+1.;cash-=amt+charge
                allorders.append(dict(day=day,signal=decision['date'],ticker=t,notional=amt,price=quoted[t],cost=charge))
            units={t:q for t,q in units.items() if abs(q*quoted[t])>1.e-6};assert min([cash,*[q*quoted[t] for t,q in units.items()]])>=-1e-6
            decision['executed']=day;decision['days_deferred']=i-target_i;decision['fill_status']='eseguito';pending=None
    if pending is not None:pending[2]['fill_status']='pendente_a_fine_periodo'
    nav=pd.DataFrame(nav).set_index('day').nav
    return pd.DataFrame(records),pd.DataFrame(allorders),nav


def metrics(panel,method,bps,lag,decisions,trades,nav):
    daily=nav.rename('nav').reset_index()
    dates=panel.opens.index; forms=panel.plans.loc['2022-01-01':].index
    firsts=pd.DatetimeIndex([dates[dates.get_loc(d)+lag] for d in forms]); navs=nav.reindex(firsts)
    rr=(navs.shift(-1)/navs-1).iloc[:-1];monthly=pd.DataFrame({'date':forms[:-1],'start':firsts[:-1],'end':firsts[1:],'net':rr.to_numpy()})
    annual=(nav.iloc[-1]/nav.iloc[0])**(365.2425/(nav.index[-1]-nav.index[0]).days)-1
    turn=trades.notional.abs().div(trades.day.map(nav)).sum() if len(trades) else 0.
    perf=dict(months=len(rr),cagr=annual,maxdd=(nav/nav.cummax()-1).min(),turnover_sum=turn,turnover_per_cycle=turn/len(rr),
              fee=trades.cost.sum() if len(trades) else 0.,orders=len(trades),changes=sum(decisions.status=='sostituzione'),
              fills_changed=sum((decisions.status=='sostituzione')&decisions.executed.notna()),deferred=int((decisions.days_deferred>0).sum()),
              incomplete_orders=int(decisions.executed.isna().sum()),ending_nav=nav.iloc[-1])
    return perf,monthly,daily


def ranking(panel,method,decisions):
    stats=[];selections=decisions.set_index('date'); closure=panel.plans.index[-1]
    for d,gr in panel.data[panel.data.date.isin(selections.index)].groupby('date'):
        row=selections.loc[d];g=gr.drop_duplicates('family').copy()
        if len(g)<3 or not row.b:continue
        score='rank' if method=='BASE' else method
        ix=g.role.ne('A') & g[score].notna() & g.y.notna(); k=g.loc[ix]
        spearman=k[score].rank().corr(k.y.rank()) if len(k)>=3 and k[score].nunique()>1 and k.y.nunique()>1 else np.nan
        if method=='BASE':spearman=-spearman
        strict=g.y.notna().all() and g.end.max()<=closure
        # Fractional credit across tied winners / tied second place.
        win=recall=np.nan
        if strict:
            picked=g.ticker.isin([row.a,row.selected]);by_y=g.groupby('y').size().sort_index(ascending=False)
            best=by_y.index[0];win=float((picked & (g.y==best)).sum()/by_y.iloc[0]); remaining=2.;captured=0.
            for level,n in by_y.items():
                quota=min(remaining,n);captured+=quota/n*(picked & (g.y==level)).sum();remaining-=quota
                if remaining==0:break
            recall=captured/2
        stats.append(dict(date=d,candidates=len(g),outcomes=g.y.notna().sum(),ranked=len(k),spearman=spearman,best=win,top2_recall=recall))
    return pd.DataFrame(stats)
