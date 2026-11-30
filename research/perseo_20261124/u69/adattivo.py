"""Metodo unico che delega l'ordine del paniere e le prime due posizioni ai precedenti locali."""
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import rankdata, spearmanr
from statistica import OUT, calculate

EXPERTS = ['BASE','ANALOGHI_GEN','GRUPPI_GEN']

def choose(past):
    if past.date.nunique()<=12:
        return 'BASE','BASE'
    hit = past.groupby('model').hit.mean().reindex(EXPERTS)/2
    ic = past.groupby('model').ic.mean().reindex(EXPERTS)
    hit.loc['BASE']+=.05
    ic.loc['BASE']+=.015
    return ic.idxmax(),hit.idxmax()

def run(out):
    current=pd.read_csv(out/'MESI.csv')
    dev=pd.read_csv(out/'SVILUPPO_ESPERTI.csv')
    fits=pd.read_csv(out/'FIT.csv').set_index(['market','date'])
    history=pd.concat([dev,current[current.lag.eq(0)&current.model.isin(EXPERTS)]])
    all_records,logs=[],[]
    for market, panel in current.groupby('market'):
        with np.load(out/f'RANGHI_{market}.npz') as data:
            book=dict(data)
        market_past=history[history.market==market]
        for t,stamp in enumerate(book['dates']):
            fit=fits.loc[(market,stamp)]
            past=market_past[market_past.end<fit.cutoff].dropna(subset=['hit','ic'])
            complete=past.groupby('date').model.nunique().eq(3)
            valid=complete.index[complete][-24:]
            past=past[past.date.isin(valid)]
            ic_expert, top_expert=choose(past)
            logs.append(dict(market=market,date=stamp,cutoff=fit.cutoff,ultimo_esito=past.end.max(),
                             mesi=len(valid),classifica=ic_expert,coppia=top_expert))
            positions=book[ic_expert][t]
            ids=np.flatnonzero(positions>0)
            order=ids[np.argsort(positions[ids],kind='stable')]
            group=book['clusters'][t];rep=book['reps'][t]
            rows=panel[(panel.date==stamp)&(panel.model==top_expert)].sort_values('lag')
            adopted=rows.iloc[0]
            picked=[]
            if adopted.active:
                names=book['names'][rep[ids]]
                for ticker in (adopted.A,adopted.B):
                    col,=ids[names==ticker]
                    picked.append(col)
                assert group[picked[0]]>=0 and group[picked[1]]>=0 and group[picked[0]]!=group[picked[1]]
            promoted=np.r_[np.array(picked,dtype=int),order[~np.isin(order,picked)]]
            strength=book['MID_'+ic_expert][t].copy()
            if picked:
                strength[picked]=[strength.max()+2,strength.max()+1]
            for row in rows.to_dict('records'):
                lag=row['lag']
                y=book['pct'+str(lag)][t]
                available=ids[np.isfinite(y[ids])]
                top=y[promoted[:10]]
                row.update(model='ADATTIVO',ic=spearmanr(strength[available],y[available]).statistic,
                           hit10=(top[np.isfinite(top)]>=.75).mean(),obs10=np.isfinite(top).sum())
                all_records.append(row)
    events=pd.DataFrame(all_records)
    events.to_csv(out/'ADATTIVO_MESI.csv',index=False,float_format='%.12g')
    pd.DataFrame(logs).to_csv(out/'ADATTIVO_SCELTA.csv',index=False)
    calculate(pd.concat([current,events],ignore_index=True),out)
if __name__=='__main__':
    run(OUT)
