"""Motore EQ05 con calendario parametrico e controllo delle aperture osservate."""
from regole import *
def single(picks,w,bp,lag,dates,m,years,o,op,plans,observed):
    n=o.shape[1]
    capital=10000.
    v=np.full(len(dates),capital)
    days=plans+lag
    orig=days.copy()
    # Nessun eseguito su cedole o prezzi sintetici. Nessuna revisione della decisione.
    retained=[];prior=np.array([],int);missed=wait=0
    if observed is not None:
        for j,k in enumerate(orig):
            limit=orig[j+1] if j+1<len(orig) else m[-1]
            active=np.union1d(prior,picks[j])
            while k<limit and not observed[k,active].all():k+=1
            if k==limit:
                missed+=1
                continue
            days[j]=k;prior=picks[j];retained.append(j);wait+=int(k>orig[j])
        days=days[retained];picks=picks[retained];w=w[retained]
    cash=capital
    units=np.zeros(n)
    held=np.array([],int)
    records=[]
    for t,(i,h) in enumerate(zip(days,np.r_[days[1:],m[-1]])):
        new=picks[t]
        active=np.union1d(held,new)
        price=o[i,active]
        assert np.isfinite(price).all()
        before=units[active]*price
        gross=cash+before.sum()
        assert abs(v[i]-gross)<1e-6
        shares=np.zeros(len(active))
        shares[np.searchsorted(active,new)]=w[t]
        net=gross
        for _ in range(20):
            delta=shares*net-before
            fee=(abs(delta)>1e-7)*1.+abs(delta)*bp/10000
            after=gross-fee.sum()
            if abs(after-net)<1e-10:break
            net=after
        assert abs(after-net)<1e-9
        traded=np.flatnonzero(abs(delta)>1e-7)
        for q in traded:records.append((i,active[q],delta[q]/price[q],fee[q]))
        cash-=np.sum(delta+fee)
        assert abs(cash-(1-sum(w[t]))*net)<1e-6 and cash>=-1e-6
        units[active]=shares*net/price
        held=new
        v[i+1:h+1]=cash+op[i+1:h+1,new]@units[new]
    fills=np.array(records,dtype=[('day','i4'),('id','i4'),('qty','f8'),('fee','f8')])
    d=fills['day'];z=fills['id'];q=fills['qty'];f=fills['fee']
    assert np.isin(d,days).all()
    np.testing.assert_allclose(f,1+abs(o[d,z]*q)*bp/1e4,atol=1e-8)
    ids,inv=np.unique(z,return_inverse=True)
    flows=np.zeros((len(dates),len(ids)))
    np.add.at(flows,(d,inv),q)
    change=(flows.cumsum(axis=0)[:-1]*np.diff(op[:,ids],axis=0)).sum(axis=1)-np.bincount(d,weights=f,minlength=len(v))[:-1]
    error=np.max(abs(capital+change.cumsum()-v[1:]))
    assert error<1e-5 and (v>0).all()
    R=v[m[1:]]/v[m[:-1]]-1
    dd=1-v/np.maximum.accumulate(v)
    stats=dict(final=v[-1],cagr=(v[-1]/capital)**(1/years)-1,dd=dd.max(),trough=dates[dd.argmax()],
         sharpe=np.sqrt(12)*R.mean()/R.std(ddof=1),sortino=np.sqrt(12)*R.mean()/np.sqrt(np.mean(np.minimum(R,0)**2)),
         orders=len(q),cost=f.sum(),exposure=w.sum(axis=1).mean(),y24=v[m[12]]/capital-1,
         y25=v[m[24]]/v[m[12]]-1,y26=v[-1]/v[m[24]]-1,error=error,wait=wait,missed=missed)
    return stats,v,R,fills

def run(area):
    z=np.load(tmp/(area+'_piani.npz'))
    picks,w,plans=z['picks'],z['weights'],z['plans']
    R=picks.shape[1]
    if area=='AZ':
        sys.path.insert(0,'eq07')
        import strategie as base
        dates,o,op,obs=base.dates,base.o,base.op,None
        old=np.load('tmp07/simulazioni.npz')
        baseline=old['nav'][0]
        np.testing.assert_array_equal(z['names'],base.names)
    else:
        data=np.load(tmp/(area+'_input.npz'))
        dates=pd.DatetimeIndex(data['dates'])
        obs=data['observed']
        o=data['O']
        # Per il tratto prima della quotazione non ci sono posizioni.
        prev=np.vstack([data['C'][0],data['C'][:-1]])
        op=np.where(obs,o,np.where(np.isfinite(prev),prev,0.))
        np.testing.assert_array_equal(z['names'],data['names'])
    m=np.flatnonzero((dates.year>=2024)&~dates.to_period('M').duplicated())
    assert len(m)==35 and m[-1]==len(dates)-1
    years=(dates[-1]-dates[m[0]]).days/365.2425
    rows=[];monthly=[];counts=[];fills=[];nav=np.empty((7,4,R,35))
    for i,tag in enumerate(models):
        for j,(sc,(bps,delay)) in enumerate(scenarios.items()):
            for r in range(R):
                st,v,rr,f=single(picks[i,r],w[i,r],bps,delay,dates,m,years,o,op,plans,obs)
                if i==0 and area=='AZ':np.testing.assert_array_equal(v,baseline[j,r])
                if obs is not None:assert obs[f['day'],f['id']].all()
                rows.append(dict(area=area,model=tag,scenario=sc,rep=r,**st))
                nav[i,j,r]=v[m]
                counts.append(len(f));fills.append(f)
                if r==0:
                    for h,x in enumerate(rr):
                        monthly.append(dict(area=area,model=tag,scenario=sc,month=dates[m[h]].strftime('%Y-%m'),net=x,nav=v[m[h+1]]))
        print(area,tag,len(rows),flush=True)
    save(rows,'conti_'+area);save(monthly,'mesi_'+area)
    np.savez_compressed(tmp/(area+'_eseguiti.npz'),nav=nav,models=models,scenarios=list(scenarios),m=m,
                        lengths=counts,fills=np.concatenate(fills))
    print(area,'OK',len(rows),sum(counts),max(x['error'] for x in rows),sum(x['missed'] for x in rows))
if __name__=='__main__':run(sys.argv[1])
