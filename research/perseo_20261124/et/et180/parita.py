from strategie import *
from concurrent.futures import ProcessPoolExecutor
def test(m):
    rows=[]
    for rule in [U,'F0000','T0000',E,'F7']:
        t,d=nastro(m,rule)
        for sc in SC:
            x=sim(m,rule,sc,t,d)
            key=(m,rule,sc)
            a=C.fills(x)
            h=ORD[key]
            pd.testing.assert_frame_equal(h[a.columns].reset_index(drop=True),a,atol=1.e-7,rtol=0.)
            v=NAV[key]
            assert x.days.equals(pd.DatetimeIndex(v.date))
            err=abs(x.nav-v.nav.values).max()
            cash=10000-np.bincount(x.i,x.v+x.fee,minlength=len(x.nav)).cumsum()
            diff=np.max(abs(cash[:-1]-v.cash.values[:-1]))
            assert err<1.e-7 and diff<1.e-7,(m,rule,sc,err,diff)
            rows.append(dict(market=m,rule=rule,scenario=sc,orders=len(a),opens=len(x.nav),err_nav=err,err_cash=diff,rebuilt=x.err))
    return rows
def archive(prefix):
    part=C.et.read(C.et.R/(prefix+'_fasi.csv.gz')).query("version=='D2' and phase==0").copy()
    part['rule']=part.reference.map({'UNICA':'U','F8':'F'})+part.code.map({'confronto':'0000','combinata':'0000'})
    part.loc[part.code.eq('combinata'),'rule']=part.loc[part.code.eq('combinata'),'reference'].map({'UNICA':'T0000','F8':'E0000'})
    extra=C.et.read(C.et.R/(prefix+'.csv.gz')).query("version=='D2' and rule=='F7'")
    return dict(tuple(pd.concat([part,extra]).groupby(['market','rule','scenario'])))
if __name__=='__main__':
    check();check('congelato.sha256')
    ORD=archive('ordini');NAV=archive('serie')
    with ProcessPoolExecutor(max_workers=3,mp_context=__import__('multiprocessing').get_context('fork')) as ex:
        tab=save(sum(ex.map(test,MARK),[]),'parita.csv')
    assert len(tab)==60
    print(tab[['opens','orders']].sum(),tab[['err_nav','err_cash','rebuilt']].max())
