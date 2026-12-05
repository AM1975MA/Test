"""Reconcile fills and score the predeclared U97 experiments."""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score, roc_auc_score
from pausa import ROOT,EXCLUDE

FILES=['nav.csv.gz','ordini.csv.gz','diagnosi.csv.gz','transizioni.csv.gz','previsioni.csv.gz']

def read(root,file):
    return pd.read_csv(root/file,parse_dates=['date'])

def performance(g):
    years=(g.date.iloc[-1]-g.date.iloc[0]).days/365.2425
    return (g.nav.iloc[-1]/g.nav.iloc[0])**(1/years)-1,(g.nav/g.nav.cummax()-1).min()

def monthly(nav):
    # Month-start opens, plus the same terminal date, for paired portfolio returns.
    g=nav[~nav.date.dt.to_period('M').duplicated()].set_index('date').nav
    return g.pct_change().dropna()

def block_ci(values,n=6):
    v=np.asarray(values);nobs=len(v)
    rng=np.random.default_rng(9701)
    starts=rng.integers(0,nobs,(5000,(nobs+n-1)//n,1))
    take=((starts+np.arange(n))%nobs).reshape(5000,-1)[:,:nobs]
    return np.mean(v),*np.quantile(v[take].mean(axis=1),[.025,.975])

def reconcile(g,orders,ds,tickers,op,close):
    cash=10000.;qty=np.zeros(len(tickers));marks=np.zeros(len(qty))
    trades=dict(tuple(orders.groupby('date')));maximum=0.
    for row in g.itertuples():
        t=ds.get_loc(row.date);good=np.isfinite(op[t]);marks[good]=op[t,good]
        maximum=max(maximum,abs(row.nav-cash-qty@marks))
        if row.date in trades:
            z=trades[row.date];js=tickers.get_indexer(z.ticker)
            assert np.all(js>=0) and np.allclose(z.prezzo,op[t,js],rtol=1e-10)
            amount=z.qty*z.prezzo
            np.testing.assert_allclose(z.costo,1+abs(amount)*row.pb/10000,atol=1e-7)
            cash-=np.sum(amount+z.costo)
            np.add.at(qty,js,z.qty)
            assert qty.min()>-1e-6 and cash>-1e-4
        good=np.isfinite(close[t]);marks[good]=close[t,good]
    assert maximum<1e-4
    return maximum

def verify(market,cache,full,prefix,stats,events,diffs,checks):
    root=full/market
    refnav=read(ROOT/'u94/results','nav_standard.csv.gz').query('market==@market')
    old=read(ROOT/'u96/prime_prove/risultati'/market,'nav.csv.gz').query("modello=='personale' & ritardo==0 & pb==15")
    nav,orders,diag,trans,pred=[read(root,f) for f in FILES]
    cutoff=pd.Timestamp('2024-06-14')
    for f,large in zip(FILES,[nav,orders,diag,trans,pred]):
        small=read(prefix/market,f)
        if f.startswith('previsioni'):part=large[large.date<=small.date.max()]
        elif f.startswith('ordini'):part=large[large.date<cutoff]
        else:part=large[large.date<=cutoff]
        pd.testing.assert_frame_equal(small.reset_index(drop=True),part.reset_index(drop=True),check_exact=True)
    ref=nav.query("base=='U96' & metodo=='base' & pb==15 & lag==0")
    assert np.array_equal(old.date,ref.date)
    err96=np.max(abs(old.nav.to_numpy()-ref.nav.to_numpy()));assert err96<1e-6
    cols=['base','metodo','pb','lag']
    grouped_orders={key:g for key,g in orders.groupby(cols)}
    fee_error=[]
    with np.load(cache/(market+'.npz')) as bars:
        ds=pd.DatetimeIndex(bars['dates']);tickers=pd.Index(bars['names']);op=bars['open'];cl=bars['close']
    for key,g in nav.groupby(cols):
        os=grouped_orders[key]
        fee_error.append(reconcile(g,os,ds,tickers,op,cl))
        for start in ('2020-01-02','2024-01-02'):
            sg=g[g.date>=start]; so=os[os.date>=start]
            cagr,draw=performance(sg)
            stats.append([market,start,*key,cagr,draw,sg.esposizione.mean(),len(so),so.date.nunique(),so.costo.sum(),sg.nav.iloc[-1]])
    for start in ('2020-01-02','2024-01-02'):
        name='NATIVO_ROSA_SECONDA' if market=='EU' else 'NATIVO_CONTROLLO'
        sel=refnav[refnav.date>=start].copy();sel['nav']=sel[name]
        stats.append([market,start,'riferimento','nativo',15,0,*performance(sel),np.nan,np.nan,np.nan,np.nan,sel.nav.iloc[-1]])
        g=pred[pred.date>=start]
        for j,label in enumerate(('ripartenza','cedimento')):
            y=g.evento.eq(j).to_numpy()
            for method in [*EXCLUDE,'storico']:
                scores=g[method+'_'+label].to_numpy()
                events.append([market,start,label,method,len(y),g.date.nunique(),y.sum(),y.mean(),
                        roc_auc_score(y,scores),average_precision_score(y,scores),np.mean((y-scores)**2)])
        for book in ('U96','coppie'):
            g=nav[(nav.date>=start)&(nav.base==book)&(nav.pb==15)&(nav.lag==0)]
            rr={m:monthly(v) for m,v in g.groupby('metodo')}
            for b in ('base','canale'):
                diff=rr['canale_ml']-rr[b];avg,lo,hi=block_ci(diff)
                diffs.append([market,start,book,b,len(diff),avg,lo,hi,(diff>0).sum()])
    checks.append([market,len(old),err96,max(fee_error),len(nav),len(orders),len(pred),len(trans),len(diag)])

if __name__=='__main__':
    a=argparse.ArgumentParser()
    for arg in ('cache','full','prefix','out'):a.add_argument(arg,type=Path)
    a.add_argument('markets',nargs='+')
    opts=a.parse_args();opts.out.mkdir(exist_ok=True,parents=True)
    stats=[];events=[];diffs=[];checks=[]
    for m in opts.markets:verify(m,opts.cache,opts.full,opts.prefix,stats,events,diffs,checks)
    for name,rows,cols in [
        ('conti',stats,'mercato dal base metodo pb lag cagr maxdd esposizione ordini sedute_ordini costi nav_finale'),
        ('fasi',events,'mercato dal evento modello casi date eventi frequenza auc average_precision brier'),
        ('delta_mensile',diffs,'mercato dal base confronto mesi medio lim_inf lim_sup mesi_positivi'),
        ('verifiche',checks,'mercato sedute errore_u96 errore_ledger righe_nav ordini previsioni transizioni diagnosi')]:
        pd.DataFrame(rows,columns=cols.split()).to_csv(opts.out/(name+'.csv'),index=False,float_format='%.10g')
