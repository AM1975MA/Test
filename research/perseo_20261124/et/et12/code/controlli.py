from estensione import *
def verify(m):
    v='D2';u=prepare(v,m);days=u.c.days
    b,a=paths(v,m,0)
    x=scenario(v,m,'UNICA','base');y=scenario(v,m,'F8','base',custom=a)
    g=metrics(x);h=metrics(y)
    # Rebuild holdings immediately after the opening orders and before the intraday stops.
    qty=y.a['quantity'].copy();f=y.f[y.f.kind.eq('STOP')]
    ii=days.get_indexer(f.date);jj=pd.Index(y.q['tickers']).get_indexer(f.ticker)
    np.add.at(qty,(ii,jj),-f.notional/f.price)
    q=y.q;p=q['PC'];o=q['O'];lo=np.where(q['low_observed'],np.minimum(o,q['L']),o)
    inv=(qty>1.e-8)&q['observed']&(y.d>.055)&(lo<=p*.945)&(o>p*(1-y.d))
    inv[:u.c.start]=False;inv[-1]=False;inv[:,-2:]=False
    out=[]
    def record(z,k,j,reason,unit,through):
        assert np.max(abs(z.nav[:k+1]-y.nav[:k+1]))<1.e-7
        r=metrics(z)
        out.append(dict(market=m,date=days[k],through=days[through-1],kind=reason,ticker=unit,
            distance=y.d[k,j] if j is not None else np.nan,cagr=r['cagr'],advantage=r['cagr']-g['cagr'],original=h['cagr']-g['cagr'],
            effect=h['cagr']-r['cagr'],mdd=r['mdd'],orders=r['orders'],error=r['error']))
    for k,j in zip(*np.where(inv)):
        z=scenario(v,m,'F8','base',custom=a,fixed=(k,j))
        assert any(e['signal_index']==k and e['ticker']==q['tickers'][j] for e in z.st)
        record(z,k,j,'stop',q['tickers'][j],k+1)
    for k,e in segments(np.max(abs(a-b),1)>1.e-10):
        new=a.copy();new[k:e]=b[k:e]
        z=scenario(v,m,'F8','base',custom=new)
        record(z,k,None,'trail',' + '.join(q['tickers'][u.ids[k]]),e)
    checks=[]
    for d in ['2024-06-14','2025-06-30']:
        c=prepare(v,m,d)
        t=target(c,c.con.visible&c.con.state,residual='Limitata')
        t[:c.c.start]=c.c.tape[:c.c.start]
        z=scenario(v,m,'F8','base',cut=d,custom=t)
        err=np.max(abs(z.nav-y.nav[:len(z.nav)]))
        assert err<1.e-7 and np.allclose(t,a[:len(t)],rtol=0,atol=1.e-10)
        pd.testing.assert_frame_equal(y.f[y.f.date<pd.Timestamp(d)].reset_index(drop=True),z.f,rtol=0,atol=1.e-7)
        checks.append(dict(market=m,cut=d,error=err,n=len(z.f)))
    return out,checks
def main():
    with ProcessPoolExecutor(max_workers=3) as pool:
        out=list(pool.map(verify,MARKETS))
    save(pd.DataFrame(sum([p[0] for p in out],[])),'omissioni_totali.csv')
    save(pd.DataFrame(sum([p[1] for p in out],[])),'prefissi_extra.csv')
    b=pd.read_csv(R/'fasi.csv',float_precision='round_trip')
    k=['version','market','phase','scenario']
    z=b[b.reference=='F8'].merge(b[b.reference=='UNICA'][k+['base_cagr']].rename(columns={'base_cagr':'unica'}),on=k,validate='1:1')
    z['delta_unica']=z.cagr-z.unica
    save(z,'confronto_intero.csv')
    print('OK')
if __name__=='__main__':main()
