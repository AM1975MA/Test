"""Rebuild UNICA positions immediately after first monthly open from signed fills."""
from freeze import *
sys.path.insert(0,str(P/'et96'))
from engine96 import data,c
def run():
    plans=pd.read_csv(P/'et114/out/plans.csv')
    pos=[];check=[]
    for m in M:
        with data(m) as h:
            r=c.run_native(h.pk,h.tape,'base')
            ref=pd.read_csv(P/f'et114/out/nav_{m}.csv.gz',float_precision='round_trip')
            v=r['nav']
            assert np.array_equal(v.index.strftime('%Y-%m-%d'),ref.date)
            error=max(abs(v.values-ref.UNICA_base.values));assert error<1e-7
            fills=r['fills']
            orig=pd.read_csv(P/f'et114/out/orders_{m}.csv.gz',float_precision='round_trip').query("key=='UNICA_base'").copy()
            orig.date=pd.to_datetime(orig.date)
            fields=['date','ticker','kind','notional','fee']
            pd.testing.assert_frame_equal(orig[fields].reset_index(drop=True),fills[fields].reset_index(drop=True),atol=1e-7,rtol=0)
            q=r['q'];names=pd.Index(q['tickers'])
            l=c.reconcile(pd.DataFrame(q['O'],columns=names,index=v.index),fills,15)
            assert abs(l['nav']-v.values).max()<1e-7
            check.append(dict(market=m,n_orders=len(orig),max_nav_error=error))
            for a in plans[plans.market==m].itertuples():
                k=v.index.get_loc(a.date)
                held=set(names[l['quantity'][k]>1e-7])
                assert all('CASH' in t for t in names[-2:])
                target=set(names[:-2][h.tape[k,:-2]>1e-12])
                assert target=={i for i,w in [(a.buy,a.buy0),(a.sell,a.sell0)] if w>0},(m,a.date,target,a.buy,a.buy0,a.sell,a.sell0,names[-3:],held)
                for tk in sorted(held|target|{a.buy,a.sell}):
                    pos.append(dict(market=m,date=a.date,ticker=tk,target=tk in target,held=tk in held))
    save(pos,'positions');save(check,'controls')
if __name__=='__main__':run()
