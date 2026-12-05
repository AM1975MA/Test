"""Validate the daily ledgers and truncated runs, then summarise matched windows."""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score, average_precision_score
from fasi import PROJECT, PHASE

def ordered(path,name):
    return pd.read_csv(path/name,parse_dates=['date'])

def performance(nav):
    years=(nav.date.iloc[-1]-nav.date.iloc[0]).days/365.25
    return (nav.nav.iloc[-1]/nav.nav.iloc[0])**(1/years)-1,(nav.nav/nav.nav.cummax()-1).min()

def bootstrap_separation(df,j,mask):
    # A date-balanced difference in event rates for top and bottom fifth by phase probability.
    means=[]
    for _,g in df[mask].groupby('date'):
        if len(g)<10:continue
        g=g.sort_values('p'+str(j+1),kind='stable')
        k=len(g)//5
        means.append((g.esito.iloc[-k:]==j).mean()-(g.esito.iloc[:k]==j).mean())
    if not means:return np.nan,np.nan,np.nan,0
    a=np.asarray(means);n=len(a);rng=np.random.default_rng(9601)
    starts=rng.integers(0,n,(2000,(n+5)//6,1))
    take=((starts+np.arange(6))%n).reshape(2000,-1)[:,:n]
    return a.mean(),*np.quantile(a[take].mean(axis=1),[.025,.975]),n

def main(cache,full,prefix,out,markets):
    out.mkdir(exist_ok=True,parents=True)
    reference=ordered(PROJECT/'u94/results','nav_standard.csv.gz')
    performance_rows=[]; phases=[]; audit=[]; ranking=[]; pairwise=[]
    for market in markets:
        folder=full/market
        nav,orders,pred,decision,fit=[ordered(folder,s) for s in ['nav.csv.gz','ordini.csv.gz','previsioni.csv.gz','decisioni.csv.gz','fit.csv']]
        with np.load(cache/(market+'.npz')) as bars:
            ds=pd.DatetimeIndex(bars['dates']);names=pd.Index(bars['names']);op=bars['open'];cl=bars['close']
        n=len(names); errors=[]
        for (mode,fee,lag),g in nav.groupby(['modello','pb','ritardo']):
            selected=orders[(orders.modello==mode)&(orders.pb==fee)&(orders.ritardo==lag)]
            cash=10000.;qty=np.zeros(n);marks=np.zeros(n)
            trades={k:v for k,v in selected.groupby('date')}
            for row in g.itertuples():
                t=ds.get_loc(row.date);obs=np.isfinite(op[t]);marks[obs]=op[t,obs]
                rec=cash+qty@marks
                assert abs(rec-row.nav)<1e-4,(market,row,rec)
                errors.append(abs(rec-row.nav))
                if row.date in trades:
                    z=trades[row.date];ids=names.get_indexer(z.ticker)
                    assert (ids>=0).all() and np.allclose(z.prezzo,op[t,ids],rtol=1e-10)
                    assert np.allclose(z.costo,1+abs(z.qty*z.prezzo)*fee/10000,atol=1e-8)
                    cash-=np.sum(z.qty*z.prezzo+z.costo)
                    np.add.at(qty,ids,z.qty)
                    assert cash>=-1e-4 and qty.min()>-1e-7
                obs=np.isfinite(cl[t]);marks[obs]=cl[t,obs]
            for start in ('2020-01-02','2024-01-02'):
                seg=g[g.date>=start]
                ords=selected[selected.date>=start];cagr,dd=performance(seg)
                performance_rows.append([market,start,mode,fee,lag,cagr,dd,seg.esposizione.mean(),seg.posizioni.mean(),
                                         seg.posizioni.max(),len(ords),ords.costo.sum(),seg.nav.iloc[0],seg.nav.iloc[-1],
                                         (seg.posizioni==0).mean(),seg[seg.posizioni>0].date.min(),len(seg)])
        cutoff=pd.Timestamp('2024-06-14')
        checks=[]
        for a,name in ((nav,'nav.csv.gz'),(orders,'ordini.csv.gz'),(pred,'previsioni.csv.gz'),(decision,'decisioni.csv.gz'),(fit,'fit.csv')):
            small=ordered(prefix/market,name)
            if name=='ordini.csv.gz':large=a[a.date<cutoff]
            elif name=='previsioni.csv.gz':large=a[a.date<=small.date.max()]
            else:large=a[a.date<=cutoff]
            pd.testing.assert_frame_equal(large.reset_index(drop=True),small.reset_index(drop=True),check_exact=True)
            checks.append(len(small))
        audit.append([market,max(errors),*checks])
        b=reference[reference.market==market].copy()
        ref_col='NATIVO_ROSA_SECONDA' if market=='EU' else 'NATIVO_CONTROLLO'
        for ref_name,col in [('riferimento',ref_col),('indice', 'MENSILE_INDICE')]:
            b['nav']=b[col]
            for start in ('2020-01-02','2024-01-02'):
                seg=b[b.date>=start]
                dates=nav[nav.modello.eq('personale')&nav.pb.eq(15)&nav.ritardo.eq(0)&nav.date.ge(start)].date
                assert np.array_equal(dates.to_numpy(),seg.date.to_numpy())
                cagr,dd=performance(seg)
                performance_rows.append([market,start,ref_name,15,0,cagr,dd,np.nan,np.nan,np.nan,np.nan,np.nan,seg.nav.iloc[0],seg.nav.iloc[-1],np.nan,pd.NaT,len(seg)])
        for start in ('2020-01-02','2024-01-02'):
            d=pred[pred.date>=start]
            g=d[d.flessione & d.esito.isin([0,3])]
            y=g.esito.eq(0)
            for method,a,b0 in [('personale','p1','p4'),('comune','c1','c4'),('senza_forma','r1','r4'),('storico_condizionale','d0','d3')]:
                score=g[a]/(g[a]+g[b0]).clip(lower=1e-10)
                pairwise.append([market,start,method,len(g),int(y.sum()),roc_auc_score(y,score)])
            for j,label in enumerate(PHASE):
                for cond in ('tutti','flessione' if j in (0,3) else 'cedimento_precedente' if j==2 else None):
                    if cond is None:continue
                    mask=pd.Series(True,index=d.index) if cond=='tutti' else d[cond]
                    g=d[mask];y=(g.esito==j).to_numpy()
                    diff,lo,hi,nd=bootstrap_separation(d,j,mask)
                    row=[market,start,label,cond,len(g),int(y.sum()),y.mean(),nd,diff,lo,hi]
                    for pref in ('p','c','r','b','storico'):
                        # The empirical frequency baseline contains only the five event columns.
                        if pref=='storico':
                            prefix_col={'tutti':'b','flessione':'d','cedimento_precedente':'v'}[cond]
                        else:prefix_col=pref
                        prob=g[prefix_col+str(j if prefix_col in ('b','d','v') else j+1)]
                        row.extend([roc_auc_score(y,prob),average_precision_score(y,prob),np.mean((y-prob)**2)] if 0<y.sum()<len(g) else [np.nan]*3)
                    phases.append(row)
            per=[]
            for date,g in d.groupby('date'):
                if len(g)<10:continue
                g=g.sort_values('p0')
                k=len(g)//5
                per.append([date,g.p0.corr(g.ret10,method='spearman'),g.ret10.iloc[-k:].mean()-g.ret10.iloc[:k].mean()])
            a=pd.DataFrame(per,columns=['date','ic','spread'])
            ranking.append([market,start,len(a),a.ic.mean(),a.spread.mean()])
    table=pd.DataFrame(performance_rows,columns='mercato dal modello pb ritardo cagr maxdd esposizione posizioni_media posizioni_max ordini costi nav_inizio nav_fine giorni_liquidi prima_posizione sedute'.split())
    table.to_csv(out/'portafogli.csv',index=False)
    col='mercato dal fase condizione osservazioni eventi frequenza date_decili divario_quintili lim_inf lim_sup'.split()
    col += [m+'_'+q for m in ['personale','comune','senza_forma','frequenza','storico_condizionale'] for q in ['auc','average_precision','brier']]
    pd.DataFrame(phases,columns=col).to_csv(out/'fasi.csv',index=False)
    pd.DataFrame(pairwise,columns=['mercato','dal','modello','episodi','crolli','auc_crollo_vs_respiro']).to_csv(out/'crollo_vs_respiro.csv',index=False)
    pd.DataFrame(ranking,columns=['mercato','dal','date','ic_spearman','spread_quintili_10_aperture']).to_csv(out/'ranking.csv',index=False)
    pd.DataFrame(audit,columns='mercato errore_massimo_nav righe_nav_prefisso righe_ordini_prefisso righe_previsioni_prefisso righe_decisioni_prefisso righe_fit_prefisso'.split()).to_csv(out/'verifiche.csv',index=False)
    print(table.query('pb==15 & ritardo==0')[['mercato','dal','modello','cagr','maxdd','esposizione','ordini']].round(4).to_string(index=False),flush=True)

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    for arg in ('cache','full','prefix','out'):parser.add_argument(arg,type=Path)
    parser.add_argument('markets',nargs='+')
    opts=parser.parse_args();main(opts.cache,opts.full,opts.prefix,opts.out,opts.markets)
