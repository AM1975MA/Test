"""Statistiche trasversali e segnali prima dell'ordine. Nessun rendimento futuro nella graduatoria."""
from pathlib import Path
import sys
import argparse
import numpy as np
import pandas as pd

HERE=Path(__file__).resolve().parent
PROJECT=HERE.parents[1]
sys.path.insert(0,str(PROJECT/'u87_selezione'))
import fonti

def ranks_by_fund(market, date, data, assets):
    # Join identity locally. A fund listed twice counts once. Multiple share classes are
    # pooled in the same currency only: a mixed-currency family requires point-in-time FX.
    ranked=data.merge(assets,on='ticker',how='inner').sort_values(['rank','ticker'])
    if ranked.empty:
        return pd.DataFrame()
    by_id=ranked.drop_duplicates(['family','isin'])
    cc=by_id.groupby('family').ccy.nunique()
    by_id=by_id[by_id.family.isin(cc[cc==1].index)]
    g=by_id.groupby('family')[['flow','assets']].sum()
    frac=(g.flow/g.assets).rename('pressure')
    ng=len(frac)
    result=ranked.merge(frac,on='family')
    result['n_families']=ng
    threshold=frac.quantile(.9) if ng>=10 else np.nan
    result['threshold']=threshold
    result['high']=result.pressure.gt(0)&result.pressure.ge(threshold)
    result['date']=date
    result['market']=market
    return result

def run(cache,out):
    direct=pd.read_csv(cache/'issuer.csv').merge(pd.read_csv(cache/'fund_meta.csv'),on='isin')
    blackrock=pd.read_csv(cache/'ish_months.csv').merge(pd.read_csv(cache/'ish_meta.csv')[['isin','ticker','ccy']],on='isin')
    direct=pd.concat([direct,blackrock],ignore_index=True)
    if direct.duplicated(['isin','month','ticker']).any():
        raise ValueError('Identità non univoca')
    complete_through=pd.Period(max(p.name for p in (cache/'sec').iterdir()),freq='Q').end_time.normalize()
    sec=pd.read_csv(cache/'sec_flows.csv.gz',parse_dates=['available']).rename(columns={'symbol':'ticker','NET_ASSETS_start':'assets'})
    euro=fonti.csv('u69/FAMIGLIE.csv').query("market=='EU'")[['ticker','isin']].drop_duplicates()
    decisions=[];scores=[]
    for m in ['USA','EU','TR']:
        gr,plans,_=fonti.decision_data(m)
        plans=plans[plans.bps==15].sort_values('date')
        elig=gr[gr.eligible & gr['rank'].notna()][['date','ticker','rank']].copy()
        fam=fonti.categories(m)
        elig['family']=elig.ticker.map(fam).fillna(elig.ticker)
        if m=='EU':
            src=direct.drop(columns='ticker').merge(euro,on='isin')
        elif m=='TR':
            src=direct.assign(ticker=direct['isin'])
        else:
            src=direct.dropna(subset=['ticker'])
        sec_m=sec[sec.ticker.isin(elig.ticker.unique())].copy() if m=='USA' else sec.iloc[:0].copy()
        sec_m['ccy']='USD'
        sec_m['isin']=sec_m.ticker
        for plan in plans.itertuples():
            d=plan.date
            e=elig[elig.date==d].drop(columns='date')
            for method in ['EMITTENTE_M2','EMITTENTE_M1']+(['SEC'] if m=='USA' else []):
                if method=='SEC':
                    # Last quarter in the downloaded public SEC extract. When filings after
                    # that boundary might already be eligible, abstain for completeness.
                    candidates=sec_m[sec_m.available < d-pd.Timedelta(days=1)] if d-pd.Timedelta(days=2)<=complete_through else sec_m.iloc[:0]
                    frame=pd.DataFrame()
                    for age in range(1,7):
                        month=str(d.to_period('M')-age)
                        subset=candidates[candidates.month==month]
                        frame=ranks_by_fund(m,d,e,subset)
                        if not frame.empty and frame.n_families.iloc[0]>=10:
                            break
                else:
                    month=str(d.to_period('M')-(2 if method.endswith('2') else 1))
                    subset=src[(src.month==month)&(src.end < d.strftime('%Y-%m-%d'))]
                    frame=ranks_by_fund(m,d,e,subset)
                n=0 if frame.empty else int(frame.n_families.iat[0])
                z=frame[frame.ticker.eq(plan.b)] if not frame.empty else frame
                decisions.append(dict(market=m,date=d,method=method,month=month,a=plan.a,b=plan.b,
                    n=n,n_eligible=e.family.nunique(),covered=not z.empty and n>=10,
                    pressure=z.pressure.iat[0] if not z.empty else np.nan,
                    public_date=(z.available.iat[0] if method=='SEC' and not z.empty else pd.NaT),
                    accession=(z.ACCESSION_NUMBER.iat[0] if method=='SEC' and not z.empty else None),
                    threshold=frame.threshold.iat[0] if not frame.empty else np.nan,
                    high=bool(not z.empty and z.high.iat[0])))
                if n>=10:
                    scores.append(frame[['market','date','ticker','family','rank','pressure','threshold','high']].assign(method=method,month=month))
    pd.DataFrame(decisions).to_csv(out/'SEGNALI.csv',index=False)
    pd.concat(scores,ignore_index=True).to_csv(out/'PUNTEGGI.csv.gz',index=False,compression={'method':'gzip','mtime':0})

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('cache',type=Path);p.add_argument('out',type=Path);a=p.parse_args();run(a.cache,a.out)
