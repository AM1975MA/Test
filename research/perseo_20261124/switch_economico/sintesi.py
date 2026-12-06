"""Bilanci logaritmici e analisi esplorativa delle due componenti di una sostituzione."""
from pathlib import Path
import warnings
import numpy as np
import pandas as pd
from studio import END,OUT,MARKETS,prices,market,log_advantage,frame,work

years=(END-market.FIRST).days/365.2425
u94=[];nuova=[];before=[];week=[];details=[];robust=[]
d=pd.read_csv(OUT/'decisioni_full.csv',parse_dates=['start','end'])
for name in MARKETS:
    h=pd.read_csv(OUT/f'u94_{name}.csv')
    values=h.delta_log.dropna()
    gain=values[values>0];loss=-values[values<0]
    net_base=pd.read_csv(OUT/f'metriche_{name}.csv').query("rule=='U109' and fee==15 and lag==0 and period=='full'").cagr.item()
    required=np.log(1.30/(1+net_base))
    u94.append(dict(market=name,opportunities=len(h),observed=len(values),positive=len(gain),hit=len(gain)/len(values),
        mean_gain=gain.mean(),mean_loss=loss.mean(),p_even=loss.mean()/(gain.mean()+loss.mean()),
        G=gain.sum()/years,L=loss.sum()/years,log_goal=required,
        perfect_capture_fraction=required*years/gain.sum() if required>0 else np.nan))
    tab=d[d.market.eq(name)&d.eligible&d.end.notna()].copy()
    op,cl=prices(name,END);bm=market.BM[name]
    with warnings.catch_warnings():
        warnings.simplefilter('ignore',RuntimeWarning)
        roster=frame(name,work/'corrette',END).groupby('date').ticker.apply(list).to_dict()
    medians={}
    tab['uscita']=np.nan;tab['ingresso']=np.nan;tab['uscita_mediana']=np.nan;tab['rel_5']=np.nan;tab['dopo_5']=np.nan
    for i,r in tab.iterrows():
        if np.isfinite(r.delta_log):
            syms=[r.kept,r.old,r.new,bm]
            moves=op.loc[r.end,syms].to_numpy()/op.loc[r.start,syms].to_numpy()-1
            rest,old,new,b=moves
            # One cost-free benchmark as an intermediate valuation splits one net log increment exactly.
            if np.isfinite(moves).all():
                v0=(1-r.peso)*(1+rest)+r.peso*(1+old)
                vi=(1-r.peso)*(1+rest)+r.peso*(1+b)
                exit_value=np.log(vi/v0)
                tab.loc[i,['uscita','ingresso']]=[exit_value,r.delta_log-exit_value]
                key=(r.start,r.end)
                if key not in medians:
                    ids=roster[pd.Timestamp(r.formation)]
                    medians[key]=(op.loc[r.end,ids]/op.loc[r.start,ids]-1).median()
                middle=(1-r.peso)*(1+rest)+r.peso*(1+medians[key])
                tab.at[i,'uscita_mediana']=np.log(middle/v0)
        day=op.index.get_loc(r.start)
        if day+5>=len(op) or op.index[day+5]>=r.end:continue
        stocks=[r.kept,r.old,r.new]
        early=cl.iloc[day+4][stocks].to_numpy()/op.iloc[day][stocks].to_numpy()
        later=op.loc[r.end,stocks].to_numpy()/op.iloc[day+5][stocks].to_numpy()-1
        if np.isfinite(early).all():
            tab.at[i,'rel_5']=np.log(early[2]/early[1])
            if np.isfinite(later).all():tab.at[i,'dopo_5']=log_advantage(r.peso,*later)
    details.append(tab)
    allocated=tab.dropna(subset=['delta_log'])
    matched=[g for _,g in allocated.groupby('start') if len(g)==2 and not np.isclose(g.peso.iloc[0],.5)]
    best=pd.DataFrame([g.loc[g.delta_log.idxmax()] for g in matched])
    good=best[best.delta_log>0]
    low=pd.DataFrame([g.loc[g.peso.idxmin()] for g in matched])
    comparable=good.dropna(subset=['uscita','ingresso'])
    nuova.append(dict(market=name,rotazioni=len(matched),miglior_cambio=best.delta_log.clip(lower=0).sum()/years,
        solo_leggera=low.delta_log.clip(lower=0).sum()/years,rotazioni_con_guadagno=len(good),
        quota_gamba_pesante=(good.peso>.5).mean(),scorporabili=len(comparable),
        uscita=comparable.uscita.sum()/years,ingresso=comparable.ingresso.sum()/years))
    heavy=pd.DataFrame([g.loc[g.peso.idxmax()] for g in matched])
    for label,subset in [('scelta_ex_post',best),('solo_leggera',low),('solo_pesante',heavy)]:
        positive=subset[subset.delta_log>0].dropna(subset=['uscita','uscita_mediana'])
        annual_total=positive.delta_log.sum()/years
        robust.append(dict(market=name,opzioni=label,vantaggiosi=len(positive),log_annuo=annual_total,
            quota_uscita_indice=positive.uscita.sum()/positive.delta_log.sum(),
            quota_uscita_mediana=positive.uscita_mediana.sum()/positive.delta_log.sum()))
    modeled=tab[tab.stima.notna()]
    top=modeled.loc[modeled.groupby('start').stima.idxmax()]
    positive=top[top.stima>0]
    before.append(dict(market=name,positive=len(positive),osservate=positive.delta_log.count(),
        media_delta=positive.delta_log.mean(),correlazione_ranghi=top.stima.corr(top.delta_log,method='spearman')))
    e=tab.dropna(subset=['rel_5'])
    # Pick the largest early advantage, then read the unobserved, wholly subsequent return.
    chosen=e.loc[e.groupby('start').rel_5.idxmax()]
    picked=chosen[chosen.rel_5>0]
    week.append(dict(market=name,confronti=len(chosen),segnali=len(picked),osservati=picked.dopo_5.count(),
        n_positivi=(picked.dopo_5>0).sum(),media_log_successiva=picked.dopo_5.mean(),
        correlazione_ranghi=chosen.rel_5.corr(chosen.dopo_5,method='spearman')))
for file,rec in [('limiti_u94',u94),('valore_due_gambe',nuova),('score_prima_della_soglia',before),('conferma_cinque_sedute',week),('robustezza_attribuzione',robust)]:
    frame=pd.DataFrame(rec)
    frame.to_csv(OUT/f'{file}.csv',index=False)
    print(file,frame.round(5).to_string(index=False),sep='\n')
pd.concat(details).to_csv(OUT/'scomposizione.csv.gz',index=False)
