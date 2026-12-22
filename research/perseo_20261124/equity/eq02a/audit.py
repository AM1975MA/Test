"""EQ02A. Eseguire da lab dopo EQ02. Nessuna ottimizzazione."""
from pathlib import Path
import numpy as np
import pandas as pd
out=Path('eq02a')
def save(rows,name):
    pd.DataFrame(rows).to_csv(out/(name+'.csv'),index=False,float_format='%.11g')
checks=[]
def verify(src,date,ends):
    p=pd.read_csv(src+'.csv')
    for key in ends.split():
        valid=p[key].notna()
        mature=pd.to_datetime(p.loc[valid,key])
        decision=pd.to_datetime(p.loc[valid,date])
        lag=(decision-mature).dt.days
        assert lag.min()>0,(src,key,lag.min())
        checks.append(dict(file=src,reference=date,target=key,rows=len(p),observed=valid.sum(),min_prior_days=lag.min(),last_date=decision.max(),last_target=mature.max()))
verify('stock/out/rank_u94','date','last_training_end')
verify('stock/out/rank_f7','date','known last_m45 last_m6')
verify('stock/out/pesi_tempi','piano','chiusura last_target last_admission ultimo_O7 ultimoEsito')
for src in ['u94_C','teste_C']:
    verify('eq02/out/'+src,'piano','ultimo')
verify('eq02/out/f7_C','date','known last_m45 last_m6')
verify('eq02/out/freno','mese','ultimo_esito')
for code in 'BC':
    verify('eq02/out/o7_'+code,'mese','ultimo')
    verify('eq02/out/din_'+code,'cutoff','ultimoEsito')
save(checks,'tempi')
data=np.load('tmpstock/prezzi.npz')
et=np.load('tmp/prices_USA.npz')
d=pd.DatetimeIndex(data['dates'])
np.testing.assert_array_equal(et['dates'],data['dates'])
ticks=pd.Index(data['tickers'])
sec=data['sector']
op=data['O']
j,k=np.where(~np.isfinite(op))
assert len(j)==2
op[j,k]=data['C'][j-1,k]
assert et['tickers'][-2:].tolist()==['USD_CASH_A','USD_CASH_B']
etf=et['O'][:,:-2]
spy=etf[:,list(et['tickers']).index('SPY')]
assert (op>0).all() and (etf>0).all()
def vola(x):
    return np.diff(np.log(x),axis=0).std(axis=0,ddof=1)*np.sqrt(252)
dates=[d.get_loc(x) for x in ('2024-01-02','2025-01-02','2026-01-02','2026-11-02')]
passive=(op/op[dates[0]]).mean(axis=1)
markets=[]; portfolios=[]; pnl=[]; pairs=[]; annual=[]
for yr,(i,h) in enumerate(zip(dates,dates[1:]),2024):
    R=op[h]/op[i]-1
    markets.append(dict(year=yr,start=d[i],end=d[h],sessions=h-i,
        vol_stock=np.median(vola(op[i:h+1])),vol_etf=np.median(vola(etf[i:h+1])),
        vol_spy=vola(spy[i:h+1]),spy=spy[h]/spy[i]-1,passive=passive[h]/passive[i]-1,
        median_return=np.median(R),positive=(R>0).sum(),p10=np.quantile(R,.1),p90=np.quantile(R,.9)))
summary=pd.read_csv('eq02/out/sintesi.csv')
for code in 'ABC':
    z=np.load('tmp02/'+code+'/conti.npz')
    root=Path('eq02/out')/code
    plans=pd.read_csv(root/'coppie.csv')
    ctrl=pd.read_csv(root/'controllo50.csv').set_index('costi_base')
    if code=='B':
        pd.testing.assert_frame_equal(plans,pd.read_csv('eq02/out/A/coppie.csv'))
    for t in plans.itertuples():
        i,h=d.get_loc(t.piano),d.get_loc(t.fine)
        ids=ticks.get_indexer([t.a,t.b])
        assert min(ids)>=0
        R=op[h]/op[i]-1
        ranks=pd.Series(R).rank(pct=True).to_numpy()[ids]
        assert abs(R[ids].mean()-t.r50)<1e-10
        pastvol=vola(op[i-64:i])
        pairs.append(dict(code=code,year=d[i].year,plan=t.piano,end=t.fine,a=t.a,b=t.b,
            rank_a=ranks[0],rank_b=ranks[1],gross=t.r50,mean_stock=R.mean(),spy=spy[h]/spy[i]-1,
            vol63_a=pastvol[ids[0]],vol63_b=pastvol[ids[1]],median_vol63=np.median(pastvol)))
    for yr,g in pd.DataFrame([x for x in pairs if x['code']==code]).groupby('year'):
        ranks=g[['rank_a','rank_b']].to_numpy().ravel()
        vol=g[['vol63_a','vol63_b']].to_numpy().ravel()
        annual.append(dict(code=code,year=yr,plans=len(g),losers=(g.gross<0).sum(),beats_mean=(g.gross>g.mean_stock).sum(),
            beats_spy=(g.gross>g.spy).sum(),below_med=(ranks<=.5).sum(),rank_avg=ranks.mean(),rank_med=np.median(ranks),
            vol63_med=np.median(vol),vol63_universe=g.median_vol63.median(),avg_pair=g.gross.mean(),median_pair=g.gross.median(),
            best=g.gross.max(),worst=g.gross.min(),gross50=ctrl.loc[False,'r'+str(yr)],net50=ctrl.loc[True,'r'+str(yr)]))
    for b in [0,2]:
        model=z['nomi'][b]
        assert model in ('UNICA','X') and z['scenari'][0]=='base'
        nav=z['nav'][0,b,0]
        offsets=np.r_[0,z['lunghezze'].cumsum()]
        tr=z['eseguiti'][offsets[b*4]:offsets[b*4+1]]
        def cum(day):
            a=tr[tr['day']<day]
            return np.bincount(a['id'],weights=a['qty'],minlength=len(ticks))*op[day]
        for yr,(i,h) in enumerate(zip(dates,dates[1:]),2024):
            q=tr[(tr['day']>=i)&(tr['day']<h)]
            gross=cum(h)-cum(i)-np.bincount(q['id'],weights=q['qty']*q['price'],minlength=len(ticks))
            fees=np.bincount(q['id'],weights=q['fee'],minlength=len(ticks))
            net=gross-fees
            err=abs(net.sum()-(nav[h]-nav[i]))
            assert err<1e-6
            ref=summary.query("config==@code and strategia==@model and scenario=='base'")['r'+str(yr)].item()
            assert abs(net.sum()/nav[i]-ref)<1e-9
            portfolios.append(dict(code=code,model=model,year=yr,nav_start=nav[i],nav_end=nav[h],orders=len(q),
                stops=(q['stop']>0).sum(),before_cost_fixed=gross.sum()/nav[i],cost_fraction=fees.sum()/nav[i],
                net=net.sum()/nav[i],error_usd=err))
            for u in np.flatnonzero((fees>0)|(np.abs(net)>1e-6)):
                pnl.append(dict(code=code,model=model,year=yr,ticker=ticks[u],sector=sec[u],net_usd=net[u],
                    fee_usd=fees[u],points=100*net[u]/nav[i],stops=((q['id']==u)&(q['stop']>0)).sum()))
for rows,n in [(markets,'mercato'),(pairs,'piani'),(annual,'selezione'),(portfolios,'gestione'),(pnl,'contributi')]:
    save(rows,n)
print('OK',len(checks),'date checks,',len(portfolios),'accounts by year, max error USD',max(a['error_usd'] for a in portfolios))
