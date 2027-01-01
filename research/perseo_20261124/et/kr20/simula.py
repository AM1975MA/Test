"""Simulate the complete account from the common April 2024 inception. No direct NAV scaling."""
from motore_kr import tc, D, O, S, save, np, pd
from concurrent.futures import ProcessPoolExecutor
def schedule(d,f,k):
    x=np.ones(len(d))
    for r in f[f[k]].itertuples():
        end=min(r.stop,r.h+5) if k.endswith('5') and k!='K75' else r.stop
        x[r.h:end]=.90 if k.endswith('90') else .75
    return x
def calc(m,variant=''):
    e,d,ix,names,j,w,q,run=tc.markets(m)
    f=pd.read_csv(D/('azioni'+variant+'.csv')).query('area==@m').reset_index(drop=True)
    dates=d[ix:];fx=tc.rates(m,dates);cap=round(10000*fx[0],2);a=f.h.iloc[0]+1-ix
    assert a==dates.searchsorted('2025-01-01') and len(f)==22 and f.stop.iloc[-1]==len(d)-2
    assert np.array_equal(f.h[1:],f.stop[:-1])
    mult={key:schedule(d,f,key) for key in f.columns[4:]}
    ref=np.load('p09/'+m+'_conti.npz')
    out=[];days=[];fills={}
    for base in ['Z','I150']:
        for sc in S:
            tok='2024_'+sc+'_'+base
            cache={}
            for key,x in mult.items():
                flag=x.tobytes()
                if flag not in cache:
                    q['test']=q[base]*x[:,None]
                    y,o,logs,_=run(j,sc,'test',ix,cap)
                    err,mc,book=tc.audit(e,o,ix,y,sc,cap)
                    np.testing.assert_array_equal(y[:a+1],ref[tok][:a+1])
                    if np.all(x==1):
                        np.testing.assert_array_equal(y,ref[tok]);np.testing.assert_array_equal(o,ref[tok+'_ordini'])
                    cache[flag]=y,o,err,mc,book,key
                y,o,err,mc,book,alias=cache[flag];nav=y/fx
                tag=dict(area=m,base=base,scenario=sc,regola=key)
                if alias==key:fills[sc+'_'+base+'_'+key]=o
                orders=o[o['day']>=ix+a]
                t=orders['day'].astype(int)-ix
                fees=orders['fee']/fx[t];flow=abs(orders['qty']*orders['price'])/fx[t]
                out.append(dict(**tag,percorso=alias,ordini=len(orders),stop=int(orders['stop'].sum()),costi_eur=fees.sum(),
                         volumi_eur=flow.sum(),turnover_annuo_pct=100*np.sum(flow/nav[t])*252/(len(nav)-a-1),
                         investito_pct=100*(book[a+1:,2]/y[a+1:]).mean(),fattore_pct=100*x[f.h.iloc[0]:f.stop.iloc[-1]].mean(),
                         interventi=int(f[key].sum()),saldo_eur=nav[-1],inizio_eur=nav[a],min_cash=mc,err=err))
                if key==alias:
                    days.append(pd.DataFrame(dict(**tag,data=dates[a:],nav=nav[a:],attivo=book[a:,2]/fx[a:],mult=x[ix+a-1:-1])))
    pd.concat(days,ignore_index=True).to_parquet(D/(m+'_nav'+variant+'.parquet'),index=False)
    np.savez_compressed(D/(m+'_eseguiti'+variant+'.npz'),**fills)
    return out
if __name__=='__main__':
    import sys
    suf=sys.argv[1] if len(sys.argv)>1 else ''
    with ProcessPoolExecutor(max_workers=3) as pool:
        a=list(pool.map(calc,tc.AREAS,[suf]*3))
    save([r for b in a for r in b],'esecuzione'+suf)
    t=pd.read_csv(O/('esecuzione'+suf+'.csv'))
    print(len(t),t.err.max(),t.min_cash.min(),(t.regola==t.percorso).sum())
