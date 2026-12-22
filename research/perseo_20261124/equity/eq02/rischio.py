"""EQ02 · Ampiezza, crisi e ritorno al rischio sulle griglie di EQ01."""
from pathlib import Path
import numpy as np
import pandas as pd

U=Path('tmp02')
OUT=Path('eq02/out')
SRC=Path('inputs/Perseo_F29/frozen/corrette/USA.npz')
KEYS=('g','ud1','uneg','recovery','cooldown_rule')

def breadth(op,cl):
    frame=pd.DataFrame(cl)
    prior=frame.ffill().shift().to_numpy()
    gap=op/prior-1.
    def frac(ok,mask):
        n=mask.sum(1)
        return np.divide((ok&mask).sum(1),n,out=np.zeros(len(n)),where=n>0)
    def above(ref):
        return frac(cl>ref,np.isfinite(cl)&np.isfinite(ref))
    return np.column_stack([frac(gap<-.01,np.isfinite(gap)),frac(gap<0,np.isfinite(gap)),
                            above(frame.shift(21).to_numpy()),
                            above(frame.rolling(63,min_periods=40).mean().to_numpy())])

def pair5(cl,ids):
    # Le coppie vengono decise con dati disponibili prima della seduta.
    n=len(cl);j=np.arange(n)
    r=np.zeros(n)
    ok=(ids>=0).all(axis=1)&(ids<cl.shape[1]).all(axis=1)&(j>=6)
    i=j[ok,None]
    x=cl[i-1,ids[ok]]/cl[i-6,ids[ok]]-1.
    r[ok]=np.where(np.isfinite(x).all(axis=1),x.mean(1),0.)
    return r

def states(b,core,trend,r5,first=0):
    rec=trend&(r5>0.)
    cap=(b[:,2]<.32)&(b[:,3]<.32)
    g=np.where(core & np.r_[False,cap[:-1]],.66,1.)
    z=dict(g=g,ud1=b[:,0].copy(),uneg=b[:,1].copy(),recovery=rec,cooldown_rule=np.where(rec,2,0))
    for k in z:
        z[k][:first]=1 if k=='g' else 0
    return z

def reference(q):
    d=pd.DatetimeIndex(q['dates'])
    assert len(d)==1718
    syms=pd.Index(q['tickers'][:-2])
    ix=syms.get_loc('SPY')
    e=q['C'][:,:-2]
    op=q['O'][:,:-2]
    # La prima apertura richiede la chiusura del 31 dicembre 2019.
    ticks=pd.DatetimeIndex(q['calendar'])
    assert np.array_equal(ticks[-len(d):],d)
    e0=q['close'];assert np.array_equal(e0[-len(d):],e)
    op0=np.full_like(e0,np.nan);op0[-len(d):]=op
    etf=breadth(op0,e0)[-len(d):]
    sp=pd.Series(e[:,ix])
    good=(sp>sp.ewm(span=21,min_periods=21,adjust=False).mean())&(sp>sp.shift(5))
    trend=(good.rolling(2).sum().shift()==2).to_numpy()
    # Lo storico antecedente alla finestra permette di riprodurre marzo 2020.
    with np.load(SRC) as raw:
        full=pd.DatetimeIndex(raw['dates'])
        k=full.get_indexer(d)
        assert k.min()>=200 and (np.diff(k)==1).all()
        market=pd.Series(raw['close'][:k[-1]+1,list(raw['names']).index('SPY')])
        np.testing.assert_array_equal(market.to_numpy()[k],sp.to_numpy())
    weak=market/market.rolling(200,min_periods=150).mean()-1.<-.08
    vol=market.pct_change(fill_method=None).rolling(20,min_periods=15).std()*np.sqrt(252)
    core=(weak&(vol>.24)).shift(fill_value=False).to_numpy()[k]
    plan=pd.read_csv('et12/dati/piani.csv',parse_dates=['date']).query("market=='USA'").set_index('date')
    ab=plan[['a','b']].reindex(d,method='ffill')
    ids=np.column_stack([syms.get_indexer(ab[x]) for x in ('a','b')])
    assert (ids[1:]>=0).all() and (ids!=ix).all()
    five=pair5(e,ids)
    old=states(etf,core,trend,five)
    for key in KEYS:
        np.testing.assert_array_equal(old[key],q[key],err_msg=key)
    return etf,core,trend,five

def make(tag,d,op,cl,ix,p,etf,core,trend,five):
    d=pd.DatetimeIndex(d)
    ip=np.searchsorted(ix,np.arange(len(d)),side='right')-1
    ids=p[ip.clip(min=0)].copy()
    ids[ip<0]=-1
    ret=pair5(cl,ids)
    b=breadth(op,cl)
    if tag=='C':
        b=.5*(b+etf[:len(d)])
        ret=.5*(five[:len(d)]+ret)
    return states(b,core[:len(d)],trend[:len(d)],ret,int(ix[0]))

def run(tag):
    assert tag in ('B','C')
    q=np.load('tmp/prices_USA.npz')
    day=pd.DatetimeIndex(q['dates'])
    etf=reference(q)
    with np.load('tmpstock/prezzi.npz') as data,np.load(U/f'dev_{tag}.npz') as dev:
        np.testing.assert_array_equal(data['dates'],day)
        np.testing.assert_array_equal(data['tickers'],dev['tickers'])
        op=data['O'];cl=data['C'];ix=dev['ix'];p=dev['D'][0,:,:2].astype(int)
        assert (dev['cut']<ix).all()
        assert ix[0]==day.get_loc('2022-01-04')
    z=make(tag,day,op,cl,ix,p,*etf)
    # La chiusura corrente e i dati seguenti non possono alterare
    # gli stati usati alla stessa apertura.
    k=day.get_loc('2025-07-02')
    x=cl[:k+1].copy();x[-1]*=np.linspace(.1,2,x.shape[1])
    pre=make(tag,day[:k+1],op[:k+1],x,ix[ix<=k],p[ix<=k],*etf)
    for key in KEYS:
        np.testing.assert_array_equal(pre[key],z[key][:k+1])
        assert z[key].dtype==q[key].dtype and np.isfinite(z[key]).all()
    U.mkdir(exist_ok=True);OUT.mkdir(parents=True,exist_ok=True)
    np.savez_compressed(U/f'rischio_{tag}.npz',**z)
    rows=[]
    for yr in [2022,2023,2024,2025,2026]:
        sl=day.year==yr
        rows.append(dict(configurazione=tag,anno=yr,sedute=int(sl.sum()),parita_ETF_celle=len(KEYS)*len(day),
                         errori_ETF=0,errori_prefisso=0,giorni_g66=int((z['g'][sl]<1).sum()),
                         segnali_ud1=int((z['ud1'][sl]>=.70).sum()),segnali_uneg=int((z['uneg'][sl]>=.75).sum()),
                         recuperi=int(z['recovery'][sl].sum()),**{k+'_diverso_A':int(np.sum(z[k][sl]!=q[k][sl])) for k in KEYS}))
    pd.DataFrame(rows).to_csv(OUT/f'rischio_{tag}.csv',index=False)
    print(tag,'segnali di rischio verificati, parità ETF su',len(day)*len(KEYS),'celle')
    return z

if __name__=='__main__':
    import sys
    for tag in sys.argv[1:] or ['B','C']:run(tag)
