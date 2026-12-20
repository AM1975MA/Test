"""Verifica di patrimoni, pesi, ordini e cassa contro i file originali."""
from shared import *
def verify():
    events=[];audit=[];reference=[]
    ac=join('account');om=join('omitted')
    assert len(ac)==120 and not ac.duplicated(['m','arm','sc']).any()
    for m in M:
        nav=rd(D/f'nav_{m}.csv.gz');orders=rd(D/f'eseguiti_{m}.csv.gz')
        old={};fills={}
        for pfx in ['','f_']:
            old[pfx]=rd(f'et174/{pfx}nav_{m}.csv.gz');fills[pfx]=rd(f'et174/{pfx}eseguiti_{m}.csv.gz')
        for (arm,sc),g in nav.groupby(['arm','scenario']):
            g=g.reset_index(drop=True);j=orders[(orders.arm==arm)&(orders.scenario==sc)].reset_index(drop=True)
            a=ac[(ac.m==m)&(ac.arm==arm)&(ac.sc==sc)].iloc[0]
            assert g.date.is_unique and g.date.is_monotonic_increasing and g.date.iloc[-1]==a.end
            assert g.n_held.max()<=2 and (j.date<a.end).all() and (g.nav>0).all()
            fee=.003 if sc in ['joint','cost'] else .0015
            fd=np.max(abs(j.fee-1-j.notional.abs()*fee))
            cash=10000-(j.notional+j.fee).groupby(j.date).sum().reindex(g.date,fill_value=0).cumsum()
            ec=np.max(abs(cash.to_numpy()-g.cash_after.to_numpy()))
            assert ec<1.e-7 and fd<1.e-8 and cash.min()>-1.e-7
            t=g[g.date>=a.start].nav.to_numpy()
            y=(pd.Timestamp(a.end)-pd.Timestamp(a.start)).days/365.2425
            ca=(t[-1]/t[0])**(1/y)-1;dd=min(t/np.maximum.accumulate(t)-1)
            assert abs(ca-a.cagr)<1.e-10 and abs(dd-a.maxdd)<1.e-10
            if arm not in ['N','K','R']:
                key='f_' if arm.startswith('M') else ''
                def orig(x):return x[key][(x[key].arm==arm)&(x[key].scenario==sc)].reset_index(drop=True)
                x=orig(old);q=orig(fills)
                for col in ['date','a','b','event','stops','reentries','n_held','rebalance']:assert np.array_equal(g[col],x[col])
                for col in ['date','kind','ticker']:assert np.array_equal(j[col],q[col])
                def error(one,two,cols):
                    v=one[cols].values;w=two[cols].values
                    assert np.array_equal(np.isnan(v),np.isnan(w))
                    return np.nanmax(abs(v-w))
                ea=error(g,x,['nav','cash_after']);ew=error(g,x,['A','B','multiplier'])
                ef=error(j,q,['notional','quantity','fee','price'])
                assert max(ea,ef)<1.e-7 and ew<1.e-10
                reference.append(dict(m=m,arm=arm,sc=sc,days=len(g),fills=len(j),cash=ea,weight=ew,orders=ef))
            audit.append(dict(m=m,arm=arm,sc=sc,err_cash=ec,err_fee=fd,err_dd=abs(dd-a.maxdd),err_cagr=abs(ca-a.cagr)))
            j=j[j.date>=a.start].copy();j['side']=np.where(j.notional>0,'BUY','SELL')
            assert len(j)==a.orders and abs(j.fee.sum()-a.fees)<1.e-7
            events.append(j[['market','arm','scenario','date','ticker','kind','side']])
    ev=pd.concat(events,ignore_index=True);qc=join('riconciliazione','.csv.gz')
    assert len(audit)==120 and len(reference)==84 and len(ev)==ac.orders.sum()
    assert qc[['max_nav','max_quantity','max_native','max_cash']].max().max()<1.e-7 and qc.min_cash.min()>-1.e-7
    save(ac,'accounts.csv');save(om,'omissions.csv');save(qc,'control.csv')
    save(audit,'checks.csv');save(reference,'parity174.csv');save(ev,'events.csv.gz')
    print(len(audit),'conti',len(reference),'riferimenti',len(ev),'eseguiti simulati')
if __name__=='__main__':verify()
