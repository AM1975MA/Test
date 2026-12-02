"""Previsioni locali per i sostituti della sola seconda gamba."""
from dataclasses import dataclass
import numpy as np
import pandas as pd
from fonti import categories,decision_data

COLS=['ret1','ret3','ret6','ret9','ret12','vol63','rank_frac']

@dataclass
class Panel:
    market:str
    opens:pd.DataFrame
    closes:pd.DataFrame
    plans:pd.DataFrame
    data:pd.DataFrame
    audit:pd.DataFrame


def load(m,cache,cluster_sample,cut=None):
    with np.load(cache/f'{m}.npz') as raw:
        dates=pd.DatetimeIndex(raw['dates']); names=raw['names']; valid=dates<=cut if cut else np.ones(len(dates),bool)
        op=pd.DataFrame(raw['op'][valid],index=dates[valid],columns=names)
        cl=pd.DataFrame(raw['cl'][valid],index=dates[valid],columns=names)
    market_dates=cl.index
    # The latest calendar month may be incomplete but only prior months may be read.
    eom=cl.loc[~market_dates.to_period('M').duplicated(keep='last')].copy();eom.index=eom.index.to_period('M')
    logr=np.log(cl).diff()
    allr,plans,protections=decision_data(m)
    if cut: plans=plans[plans.date<=cut]
    dates=pd.DatetimeIndex(plans.date.unique()).sort_values(); families=categories(m)
    allr=allr.set_index('ticker'); generated=[];plan_rows=[];audit=[]
    for i,d in enumerate(dates):
        n=cl.index.get_loc(d); p=plans[(plans.date==d)&(plans.bps==15)].iloc[0]
        # Date-specific bps plans are checked before using the common signal.
        other=plans[(plans.date==d)&(plans.bps==30)].iloc[0]
        if not (pd.Series([p.a,p.b]).equals(pd.Series([other.a,other.b]))):
            raise ValueError(f'Coppia nominale varia con costo {m} {d}')
        pr=protections[protections.date==d].iloc[0]; a=p.a if pd.notna(p.a) else None;b=p.b if pd.notna(p.b) else None
        end=dates[i+1] if i+1<len(dates) else pd.NaT
        plan_rows.append(dict(date=d,known=p.known,end=end,a=a,b=b,core=pr.u44,bench=pr.benchmark))
        g=allr.loc[allr.date==d,['rank','eligible','score']].copy().reindex(names)
        g['family']=[families.get(t,t) for t in names];g['role']='alt';g['reason']='OK'
        if a:g.loc[a,'role']='A'
        if b:g.loc[b,'role']='B'
        g['rank_frac']=(g['rank']-1)/max(1,g['rank'].max()-1)
        months=d.to_period('M')-1
        for h in (1,3,6,9,12):
            g[f'ret{h}']=eom.loc[months]/eom.loc[months-h]-1 if months in eom.index and months-h in eom.index else np.nan
        g['vol63']=logr.iloc[max(0,n-63):n].std().where(logr.iloc[max(0,n-63):n].count()>=50)*np.sqrt(252)
        g['y']=op.loc[end]/op.loc[d]-1 if pd.notna(end) else np.nan
        g['cluster']=-1
        g.loc[~g.eligible.eq(True) | g['rank'].isna(),'reason']='non_idoneo_o_senza_rango'
        if not a or not b:
            g.loc[g.reason.eq('OK'),'reason']='genitore_senza_due_gambe'
        else:
            # Keep both incumbents observable, including those outside the eligible pool.
            g['priority']=2;g.loc[b,'priority']=1;g.loc[a,'priority']=0
            eligible=g[(g.reason=='OK') | g.role.isin(['A','B'])].copy()
            eligible=eligible.sort_values(['priority','rank'],kind='stable')
            duplicate=eligible.duplicated('family')
            g.loc[eligible.index[duplicate],'reason']='clone_famiglia'
            reps=eligible.index[~duplicate]
            history=logr.iloc[max(0,n-126):n][reps].to_numpy()
            fresh=cl.iloc[max(0,n-3):n][reps].notna().any().to_numpy()
            pos,groups,_=cluster_sample(history,fresh)
            g.loc[reps[pos],'cluster']=groups
            g.loc[g.reason.eq('OK') & g.cluster.eq(-1),'reason']='cluster_assente'
            if g.at[a,'cluster']<0 or g.at[a,'family']==g.at[b,'family']:
                g.loc[g.reason.eq('OK'),'reason']='prima_senza_cluster_o_coppia_clone'
            else:
                g.loc[g.reason.eq('OK') & (g.cluster==g.at[a,'cluster']),'reason']='cluster_prima'
            g.loc[g.role=='A','reason']='prima_fissa'
            g.loc[g.role=='B','reason']='seconda_riferimento'
            if not np.isfinite(g.loc[b,COLS].to_numpy(dtype=float)).all():
                g.loc[g.reason=='OK','reason']='dati_seconda_assenti'
            g.loc[g.reason.eq('OK') & g[COLS].isna().any(axis=1),'reason']='feature_mancanti'
        # Keep inputs of each decision and observable returns in distinct columns.
        g=g.rename_axis('ticker').reset_index().assign(date=d,end=end,known=p.known)
        audit.append(g[['date','ticker','reason','family','cluster','rank']]); g=g[g.reason.isin(['OK','prima_fissa','seconda_riferimento'])].copy()
        if len(g):
            generated.append(g)
    data=pd.concat(generated,ignore_index=True); data['faber']=np.nan;data['ridge']=np.nan
    history=[]; months_fit=[]
    for d,frame in data.groupby('date',sort=True):
        b=frame[frame.role=='B']; use=frame[frame.reason.isin(['OK','seconda_riferimento'])]
        if len(b)!=1 or len(use)<2:continue
        base=b.iloc[0]; x=use[COLS].to_numpy()-base[COLS].to_numpy(dtype=float)
        raw=x[:,:5].mean(axis=1); y=use.y.to_numpy()-base.y
        usable=np.isfinite(x).all(axis=1); obs=usable & np.isfinite(y) & (use.role.to_numpy()=='alt')
        history_m=[block for block in history if block[0]<base.known]
        if len(history_m)>=18:
            # Sufficient statistics with total weight one per formation month.
            moment=sum(v[1] for v in history_m); xy=sum(v[2] for v in history_m)
            rms=np.sqrt(np.maximum(np.diag(moment)/len(history_m),1.e-16))
            standardized=moment/np.outer(rms,rms)
            coef=np.linalg.solve(standardized+10*np.eye(len(COLS)),xy/rms)
            xx=sum(v[3] for v in history_m); fx=sum(v[4] for v in history_m)
            slope=max(0.,fx/xx) if xx>0 else 0.
            data.loc[use.index[usable],'ridge']=(x[usable]/rms)@coef
            data.loc[use.index[usable],'faber']=raw[usable]*slope
            months_fit.append(dict(date=d,training=len(history_m),latest=max(t[0] for t in history_m),slope=slope))
        if obs.any() and pd.notna(base.end):
            xx=x[obs];yy=y[obs];rr=raw[obs];n=len(xx)
            history.append((base.end,xx.T@xx/n,xx.T@yy/n,rr@rr/n,rr@yy/n))
    if months_fit:
        fits=pd.DataFrame(months_fit).set_index('date');data=data.join(fits,on='date')
    else:
        data=data.assign(training=0,latest=pd.NaT,slope=np.nan)
    return Panel(m,op,cl,pd.DataFrame(plan_rows).set_index('date'),data,pd.concat(audit))
