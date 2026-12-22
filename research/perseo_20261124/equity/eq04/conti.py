from ciclo import *
# Livelli di NAV all'apertura prima del ribilanciamento. Valutazione senza liquidazione finale.
first=np.flatnonzero(dates.year>=2024)[0]
m=np.flatnonzero((dates.year>=2024)&~dates.to_period('M').duplicated())
assert (m[:-1]+1==ix[test]).all() and m[-1]==len(dates)-1
op=o.copy()
i0,j0=np.where(~np.isfinite(op))
op[i0,j0]=c[i0-1,j0]
assert np.isfinite(op[first:]).all()
def simulate(s,rank,k,bps):
    cash=10000.
    qty=np.zeros(n)
    v=np.full(len(dates),10000.)
    orders=[]
    for u,(i,h) in enumerate(zip(ix[test],np.r_[ix[test][1:],m[-1]])):
        picks=rank[u,:k]
        values=qty*op[i]
        start=cash+values.sum()
        assert abs(v[i]-start)<1e-6
        net=start
        for _ in range(20):
            target=np.zeros(n)
            target[picks]=net/k
            delta=target-values
            active=abs(delta)>1e-7
            fee=active*1.+abs(delta)*bps/1e4
            net=start-fee.sum()
        assert abs(target.sum()+fee.sum()-start)<1e-6
        assert np.isfinite(o[i,active]).all()
        cash-=np.sum(delta+fee)
        qty+=delta/op[i]
        assert abs(cash)<1e-6 and min(qty)>-1e-8
        for j in np.flatnonzero(active):
            orders.append((i,j,delta[j]/op[i,j],fee[j]))
        v[i+1:h+1]=cash+op[i+1:h+1]@qty
    # Seconda ricostruzione per flussi monetari e variazione delle posizioni
    fills=np.array(orders,dtype=[('day','i4'),('id','i4'),('qty','f8'),('fee','f8')])
    d=fills['day'];z=fills['id'];q=fills['qty'];f=fills['fee']
    assert np.isin(d,ix[test]).all() and len(np.unique(d))==len(test)
    np.testing.assert_allclose(f,1+abs(o[d,z]*q)*bps/1e4,atol=1e-8)
    flows=np.zeros_like(op)
    np.add.at(flows,(d,z),q)
    move=(np.cumsum(flows,axis=0)[:-1]*np.diff(op,axis=0)).sum(axis=1)-np.bincount(d,weights=f,minlength=len(v))[:-1]
    err=abs(10000+move.cumsum()-v[1:]).max()
    assert err<1e-5
    R=v[m[1:]]/v[m[:-1]]-1
    DD=1-v/np.maximum.accumulate(v)
    sh=np.sqrt(12)*R.mean()/R.std(ddof=1)
    so=np.sqrt(12)*R.mean()/np.sqrt(np.mean(np.minimum(R,0)**2))
    rec=dict(model=s,k=k,bps=bps,final=v[-1],cagr=(v[-1]/10000)**(365.2425/(dates[-1]-dates[first]).days)-1,
        dd=DD.max(),trough=dates[DD.argmax()],sharpe=sh,sortino=so,orders=len(q),cost=f.sum(),
        y24=v[m[12]]/10000-1,y25=v[m[24]]/v[m[12]]-1,y26=v[-1]/v[m[24]]-1,err_usd=err)
    return rec,R,v,fills
def run():
    ranks=np.load(tmp/'rank.npz')
    accounts=[];months=[];private={}
    for s in ranks.files:
        for k in ([2] if s=='EQ02' else [2,10]):
            for bps in [15,30]:
                row,r,v,f=simulate(s,ranks[s],k,bps)
                accounts.append(row)
                key=s+'_'+str(k)+'_'+str(bps)
                private['fills_'+key]=f
                private['nav_'+key]=v
                for j,y in enumerate(r):
                    months.append(dict(model=s,k=k,bps=bps,month=dates[m[j]].strftime('%Y-%m'),net=y,nav=v[m[j+1]]))
    save(accounts,'conti')
    save(months,'rendimenti')
    np.savez_compressed(tmp/'simulazioni.npz',**private)
    print('Quadratura',len(accounts),max(x['err_usd'] for x in accounts))
if __name__=='__main__':run()
