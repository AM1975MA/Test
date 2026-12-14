from conto11 import *
def verify():
    rd=lambda f:pd.read_csv(R/f,float_precision='round_trip')
    ref=rd('riproduzione.csv')
    assert len(ref)==60 and ref.orders_checked.sum()==29644
    assert (ref[['nav_error','weight_error','cash_error','order_error']].values==0).all()
    assert len(rd('prefissi.csv'))==30 and rd('prefissi.csv').error.max()<1.e-7
    a=rd('conti.csv');assert len(a)==len(list(configurations()))==368
    assert a.error.max()<1.e-7 and a.min_cash.min()>-1.e-7
    d=rd('ripetizioni.csv');assert len(d)==274 and d.error.max()<1.e-7
    s=read(R/'serie.csv.gz');t=read(R/'ordini.csv.gz')
    items=[]
    g=['version','market','rule','scenario']
    sides={u:x for u,x in t.groupby(g)}
    for key,x in s.groupby(g):
        v,m,r,sc=key
        if v!='D2' or r not in CORE+['ET07']:continue
        dates=pd.DatetimeIndex(x.date)
        q=npz(D/v/f'{m}.npz')
        assert pd.DatetimeIndex(q['dates']).equals(dates)
        pos=np.zeros(len(q['tickers']));cash=10000.;err=0.;n=0
        trades=sides[key]
        for j in trades.itertuples():
            n+=1
            date=dates.get_loc(j.date);idx=list(q['tickers']).index(j.ticker)
            assert q['observed'][date,idx]
            if j.kind=='STOP':
                assert j.notional<0
                price=min(j.open,j.barrier)*(1-SC[sc][2]*.0001)
                assert j.open<=j.barrier+1.e-10 or (j.has_low and q['L'][date,idx]<=j.barrier+1.e-10)
            else:price=q['O'][date,idx]
            assert abs(j.price-price)<1.e-9
            assert abs(j.fee-(1+abs(j.notional)*SC[sc][0]/1.e4))<1.e-7
            pos[idx]+=j.notional/j.price;cash-=j.notional+j.fee
            assert pos[idx]>=-1.e-7
        err=abs(float(pos@q['O'][-1]+cash)-x.nav.iloc[-1])
        assert err<1.e-7 and (pos>1.e-7).sum()<=2 and cash>=-1.e-7
        items.append(dict(zip(g,key),n=n,err=err))
    save(pd.DataFrame(items),'verifica_finale.csv')
    assert len(items)==72
    for m in MARKETS:
        d=rd('costi.csv').query("until=='2026-11-02' and market==@m")
        for z in d.itertuples():
            sub=a[(a.version=='D2')&(a.scenario=='base')&(a.market==m)&(a.rule==z.rule)].iloc[0]
            assert abs(sub.cagr-z.cagr)<1.e-10
            st=rd('titoli.csv').query("market==@m and rule==@z.rule")
            assert abs(st.gross_log.sum()/z.years-z.gross_annual_log)<1.e-9
            if z.rule=='Budget':
                x=scenario('D2',m,'Budget','base')
                assert np.max((x.t*x.d)[x.c.start:,:-2])<=.04125+1.e-10
        for sc in CASES:
            row=rd('protezione.csv').query('market==@m and scenario==@sc and rule=="F8"').iloc[0]
            assert row.good+row.bad<=row.selected<=row.n
    x=rd('annuali.csv')
    years=(END-BEGIN).days/365.2425
    totals=x.groupby(g)['sum'].sum()/years
    assert np.max(abs(np.expm1(totals)-a.set_index(g).cagr))<1.e-9
    print(len(a),'conti,',len(items),'verifiche finali,',ref.orders_checked.sum(),'ordini di riferimento')
if __name__=='__main__':verify()
