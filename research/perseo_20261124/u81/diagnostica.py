"""Audit matched benchmark portfolios and package the evidence for the frozen decisions."""
from pathlib import Path
import sys
import numpy as np
import pandas as pd
from valuta81 import PRIMARY, ATTR, OUT, HERE, WORK, read, nav, indices, parent_folder, save
sys.path.insert(0,str(HERE.parent/'u78'))
from risultati import make_zip


def matched(method,ref,market,bps,tag,path,baseline):
    a=nav(path,bps);b=nav(baseline,bps)
    assert a.index.equals(b.index)
    if tag=='RECENTE':
        a=a.loc['2026-07-01':];b=b.loc['2026-07-01':]
    dates=list(a.groupby(a.index.to_period('M')).head(1).index)+[a.index[-1]]
    x=np.diff(np.log(a.loc[dates]));y=np.diff(np.log(b.loc[dates]))
    ann=lambda z:np.expm1(z*365.25/(dates[-1]-dates[0]).days)
    if tag=='INTERO':
        ix=indices(len(x))
        lo,hi=np.quantile(ann(x[ix].sum(1))-ann(y[ix].sum(1)),[.025,.975])
    else:
        lo=hi=np.nan
    return dict(market=market,bps=bps,period=tag,method=method,ref=ref,cagr=ann(x.sum()),cagr_ref=ann(y.sum()),
                delta=ann(x.sum())-ann(y.sum()),low=lo,high=hi,dd=(a/a.cummax()-1).min(),
                dd_ref=(b/b.cummax()-1).min(),total=a.iloc[-1]/a.iloc[0]-1,total_ref=b.iloc[-1]/b.iloc[0]-1,
                without_best=ann(x.sum()-(x-y).max())-ann(y.sum()),best=dates[(x-y).argmax()],
                positive_10bps=((x-y)>.001).sum(),negative_10bps=((x-y)<-.001).sum())


def main():
    variants=[];checks=[];attributions=[];identity=[]
    for parent,scope,m in PRIMARY:
        root=WORK/'calibrati/accounts'/parent/scope
        folders={v:root/v/m for v in ('FISSO_PARI','TARATO','TARATO_ATTIVO','INERZIA')}
        folders['GENITORE']=parent_folder(parent,m)
        for name in ('NAV.csv.gz','ORDINI.csv.gz'):
            selected,held=(read(folders[k]/name).query("method=='U76'").reset_index(drop=True) for k in ('TARATO','INERZIA'))
            for fee in (15,30):
                a=selected[selected.bps==fee].reset_index(drop=True)
                b=held[held.bps==fee].reset_index(drop=True)
                identity.append(dict(parent=parent,scope=scope,market=m,bps=fee,file=name,
                                     rows_model=len(a),rows_inertia=len(b),exact=a.equals(b)))

        checks.append(read(folders['INERZIA']/'CONTROLLO.csv'))
        for method,ref in [('TARATO','FISSO_PARI'),('TARATO','INERZIA'),('INERZIA','GENITORE')]:
            for fee in (15,30):
                for tag in ('INTERO','RECENTE'):
                    variants.append(dict(parent=parent,scope=scope,**matched(method,ref,m,fee,tag,folders[method],folders[ref])))
    for parent in ('U76','U78'):
        root=WORK/'accounts'/parent
        for scope in ('GLOBALE','LOCALE','SOLO_USA'):
            for method in (('PUNTUALE','GREZZO') if scope=='GLOBALE' else ('PUNTUALE',)):
                folder=root/scope/method/'TR'
                checks.append(read(folder/'CONTROLLO.csv'))
                for fee in (15,30):
                    for tag in ('INTERO','RECENTE'):
                        variants.append(dict(parent=parent,scope=scope,**matched(method,'GENITORE','TR',fee,tag,folder,parent_folder(parent,'TR'))))
    for parent,market in [('U76','EU'),('U76','TR'),('U78','TR')]:
        for fee in (15,30):
            r=nav(parent_folder(parent,market),fee)
            def growth(scope):
                s=nav(WORK/'accounts'/parent/scope/'AVVERSO'/market,fee)
                return (np.log(s.iloc[-1]/s.iloc[0])-np.log(r.iloc[-1]/r.iloc[0]))*365.25/(r.index[-1]-r.index[0]).days
            full,us,local=[growth(scope) for scope in ('GLOBALE','SOLO_USA','LOCALE')]
            attributions.append(dict(parent=parent,market=market,bps=fee,global_log_annual=full,
                  local_log_annual=local,us_log_annual=us,interaction=full-us-local))
    save(pd.DataFrame(identity),OUT/'IDENTITA_INERZIA.csv')
    save(pd.DataFrame(attributions),OUT/'ATTRIBUZIONE_TRASFERIMENTI.csv')
    save(pd.DataFrame(variants),OUT/'CONTROLLI_ECONOMICI.csv')
    save(pd.concat(checks,ignore_index=True).drop_duplicates(),OUT/'VERIFICA_ACQUISTI_EXTRA.csv')
    for market in ('USA','EU','TR'):
        files={}
        for folder in [WORK/'accounts',WORK/'calibrati/accounts']:
            for p in folder.glob('*/*/*/'+market):
                if not p.is_dir():
                    continue
                for name in ('ORDINI.csv.gz','NAV.csv.gz','PIANI_15.csv','PIANI_30.csv','FIT.csv','CONTROLLO.csv','GIUSTIFICAZIONI.csv.gz'):
                    if (p/name).is_file():
                        files[str((p/name).relative_to(WORK))]=p/name
        for folder in [WORK/'full',WORK/'calibrati/full',WORK/'grezzo',WORK/'inerzia']:
            for p in folder.glob('*/'+market+'/*'):
                if p.is_file():
                    files[str(p.relative_to(WORK))]=p
        make_zip(OUT/f'EVIDENZE_{market}.zip',files)


if __name__=='__main__':
    main()
