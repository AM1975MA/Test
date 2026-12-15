from core import *
from scipy.stats import qmc
@lru_cache(maxsize=3)
def ready(m):
    u,b,t,d=native(m)
    cl=pd.DataFrame(u.close)
    y=pd.DataFrame(np.load(et.D/'D2'/(m+'.npz'))['close'])
    log=np.log(y).diff()
    vol={w:log.rolling(w,min_periods=round(w*50/63)).std().shift().values[-u.n:] for w in range(53,74)}
    np.testing.assert_allclose(vol[63],u.c.sig,atol=1.e-10,equal_nan=True)
    rec={}
    for h in range(8,13):
        for r in range(4,7):
            v=copy.copy(u);v.recover=(cl>cl.shift(r)).shift(1,fill_value=False).values&(u.prev>cl.shift(2).rolling(h).max().values)
            z=et.trail(v,True)
            tar=et.target(v,z.visible&z.state,residual='Limitata')
            tar[:u.c.start]=b[:u.c.start];rec[h,r]=tar
    np.testing.assert_allclose(rec[10,5],t)
    return u,b,t,d,vol,rec
def random_test(args):
    m,i,a=args
    u,b,t,d,v,r=ready(m)
    lo,hi,mul=.05+.01*a[0],.11+.02*a[1],2.7+.6*a[2]
    w=53+int(21*a[3]);score=.08+.04*a[4];h=8+int(5*a[5]);lag=4+int(3*a[6])
    dd=d.copy();sig=v[w]
    dd[u.c.start:,:-2]=np.where((~u.c.ma&np.isfinite(sig)&~(u.score>=score))[u.c.start:],np.clip(sig[u.c.start:]*mul,lo,hi),lo)
    x=simulate(u.c,r[h,lag],dd)
    return dict(market=m,draw=i,low=lo,high=hi,mult=mul,window=w,cutoff=score,breakout=h,recovery=lag,**stats(x))
def powerdata(m,x,y,f7):
    per=x.days.to_period('M')
    def key(z):
        f=fills(z);f['sign']=np.sign(f.notional)
        return set(f[['date','ticker','kind','sign','price']].itertuples(index=False,name=None))
    change={a[0].to_period('M') for a in key(x)^key(y)}
    different=np.any(abs(x.t-y.t)>1e-10,axis=1)
    change.update(per[different])
    return [dict(market=m,month=str(mo),U=u,E=e,F=f,discord=int(mo in change))
        for mo,u,e,f in zip(pd.period_range('2022-01','2026-10',freq='M'),monthly(y),monthly(x),monthly(f7))]
def verify(m):
    u,b,t,d,_,_=ready(m)
    rows=[];stops=[];curves=[];primary={}
    for r,w,dd in [('E14',t,d),('UNICA',b,np.full_like(d,.055)),('Freno',b,d)]:
        for sc in SC+['slip50','variable','intere','no_primo_stop']:
            x=simulate(u.c,w,dd,sc);hits=[z for z in x.st if z['signal_index']>=u.c.start]
            rows.append(dict(market=m,rule=r,scenario=sc,**stats(x),gap=sum(z['opening_breach'] for z in hits),
                  add_stop=sum(z['newly_bought_quantity']>1.e-12 for z in hits),add_gap=sum(z['opening_breach'] and z['newly_bought_quantity']>1e-12 for z in hits)))
            if sc=='base':
                primary[r]=x
                for z in hits:
                    k=z['signal_index'];j=list(u.c.q['tickers']).index(z['ticker'])
                    stops.append(dict(market=m,rule=r,date=u.c.days[k],opening=u.c.q['O'][k,j],**z))
                curves.extend(dict(market=m,rule=r,date=dt,nav=v) for dt,v in zip(x.days[u.c.start:],x.nav[u.c.start:]))
    f7=et.scenario('D2',m,'F7','base')
    f7.days=f7.c.days
    return rows,stops,curves,powerdata(m,primary['E14'],primary['UNICA'],f7)
if __name__=='__main__':
    samples=qmc.LatinHypercube(7,seed=20261215).random(128)
    with ProcessPoolExecutor(6) as pool:
        a=list(pool.map(verify,M))
        for j,key in enumerate(['esecuzione','stop','curve','potenza_input']):write(sum([r[j] for r in a],[]),key)
        print('esecuzione terminata',flush=True)
        a=list(pool.map(random_test,[(m,i,s) for m in M for i,s in enumerate(samples)],chunksize=12))
        write(a,'perturbazioni')
