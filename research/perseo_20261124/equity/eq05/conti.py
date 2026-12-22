from rischio import *
scenarios={'base':(15,0),'costo':(30,0),'ritardo':(15,1),'insieme':(30,1)}
m=np.flatnonzero((dates.year>=2024)&~dates.to_period('M').duplicated())
assert (m[:-1]+1==plans).all() and m[-1]==len(dates)-1
years=(dates[-1]-dates[m[0]]).days/365.2425
op=o.copy()
ii,jj=np.where(~np.isfinite(op))
op[ii,jj]=c[ii-1,jj]
def single(picks,w,bp,lag):
    capital=10000.
    v=np.full(len(dates),capital)
    days=plans+lag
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
         y25=v[m[24]]/v[m[12]]-1,y26=v[-1]/v[m[24]]-1,error=error)
    return stats,v,R,fills
def run():
    data=np.load(tmp/'plans.npz')
    picks,w=data['picks'],data['weights']
    ref=np.load('tmp04/simulazioni.npz')
    res=[];main=[];months=[];balances=[];allfills=[];sizes=[]
    for i,tag in enumerate(models):
        for sc,(bp,lag) in scenarios.items():
            for rep in range(21):
                row,v,R,f=single(picks[i,rep],w[i,rep],bp,lag)
                z=dict(model=tag,scenario=sc,rep=rep,**row)
                res.append(z)
                balances.append(v)
                allfills.append(f)
                sizes.append(len(f))
                if rep==0:
                    main.append(z)
                    if tag=='EQ02' and not lag:
                        np.testing.assert_allclose(v,ref['nav_EQ02_2_'+str(bp)],atol=1e-6,rtol=0)
                    for h,x in enumerate(R):
                        months.append(dict(model=tag,scenario=sc,month=dates[m[h]].strftime('%Y-%m'),net=x,nav=v[m[h+1]]))
        print(tag,len(res),flush=True)
    save(main,'conti')
    save(months,'mesi')
    save(res,'campioni')
    np.savez_compressed(tmp/'conti.npz',nav=balances,fills=np.concatenate(allfills),lengths=sizes,m=m)
    print('Quadratura',max(r['error'] for r in res))
if __name__=='__main__':run()
