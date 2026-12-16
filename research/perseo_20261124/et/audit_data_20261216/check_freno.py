"""AD01D. Independent path cross-check against the earlier stop experiment."""
from audit import M, MARKETS, save, np, pd
from check_fills import manifest, checked_zip
from check_account import archive
from pathlib import Path
import sys

def main(folder):
    file='Perseo_ET12_ET14_Ricerca.zip'
    with checked_zip(folder/file,manifest('inputs')['inputs/ETF/'+file]) as z:
        with z.open('et12/results/serie_fasi.csv.gz') as stream:
            old=pd.read_csv(stream,compression='gzip',parse_dates=['date'],float_precision='round_trip')
    ref=archive('nav').set_index(['market','date']).sort_index()
    effects=[];months=[];measures=[]
    for m in MARKETS:
        for scenario in ['base','cost','lag','joint']:
            sample=old[(old.market==m)&(old.phase==0)&(old.scenario==scenario)]
            nav=sample.pivot(index='date',columns=['version','reference','code'],values='nav')
            k={'UNICA':('UNICA','confronto'),'F8':('F8','confronto'),'E14':('F8','combinata')}
            x=pd.DataFrame({r:nav[('D2',)+t] for r,t in k.items()})
            n=ref.loc[m]
            assert x.index.equals(n.index) and (x>0).all().all()
            err=max((x[r]-n['BASE_'+r+'_'+scenario]).abs().max() for r in ['UNICA','E14'])
            assert err<1.e-7, (m,scenario,err)
            dates=x.index[~x.index.to_period('M').duplicated()][24:]
            assert list(dates[:-1].strftime('%Y-%m'))==list(M)
            x=x.loc[dates[0]:]
            duration=(dates[-1]-dates[0]).days/365.2425
            cagr=100*((x.iloc[-1]/x.iloc[0])**(1/duration)-1)
            for r,t in k.items():
                p=x[r];delta=100*p.pct_change().dropna()
                hist=nav[('storico',)+t].loc[dates[0]:]
                assert hist.notna().all()
                measures.append(dict(market=m,scenario=scenario,rule=r,cagr_pct=cagr[r],
                    storico_pct=100*((hist.iloc[-1]/hist.iloc[0])**(1/duration)-1),
                    mdd_pct=100*(p/p.cummax()-1).min(),worst_pct=delta.min(),
                    es5_pct=delta.nsmallest(int(np.ceil(len(delta)/20))).mean()))
            for a,b in [('F8','UNICA'),('E14','F8'),('E14','UNICA')]:
                lr=100*np.diff(np.log((x[a]/x[b]).loc[dates]))
                tag=dict(market=m,scenario=scenario,left=a,right=b)
                effects.append(dict(**tag,dcagr_pp=cagr[a]-cagr[b],log_pp=lr.sum(),without3_pp=np.sort(lr)[:-3].sum(),
                    changed_days=((x[a]-x[b]).abs()>1.e-7).sum(),max_abs_error_et55=err))
                months.extend(dict(**tag,month=d,log_pp=v) for d,v in zip(M,lr))
    out=save(effects,'freno');save(months,'freno_months');risk=save(measures,'freno_risk')
    print(out[out.scenario=='base'].round(6).to_string(index=False))
    print(risk[risk.scenario=='base'].round(5).to_string(index=False))
if __name__=='__main__':main(Path(sys.argv[1]))
